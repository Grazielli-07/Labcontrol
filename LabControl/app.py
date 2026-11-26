import json
from datetime import date, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash
from db import get_connection

app = Flask(__name__)
app.secret_key = "troque-esta-chave-local"


def rows(sql, params=()):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


@app.route("/")
def dashboard():
    stats = rows("""
        SELECT (SELECT count(*) FROM equipamentos WHERE ativo),
               (SELECT count(*) FROM usuarios WHERE ativo),
               (SELECT count(*) FROM emprestimos WHERE status='ATIVO'),
               (SELECT count(*) FROM emprestimos WHERE status='DEVOLVIDO')
    """)[0]
    recentes = rows("""SELECT em.id_emprestimo,u.nome,em.data_emprestimo,
        em.data_prevista_devolucao,em.status FROM emprestimos em
        JOIN usuarios u USING(id_usuario) ORDER BY em.data_emprestimo DESC LIMIT 8""")
    return render_template("dashboard.html", stats=stats, recentes=recentes)


@app.route("/equipamentos")
def equipamentos():
    dados = rows("SELECT * FROM equipamentos_disponiveis()")
    categorias = rows("SELECT id_categoria,nome FROM categorias ORDER BY nome")
    return render_template("equipamentos.html", equipamentos=dados, categorias=categorias)


@app.route("/equipamentos/novo", methods=["POST"])
def novo_equipamento():
    tipo = request.form["tipo_controle"]
    qtd = int(request.form["quantidade"])
    patrimonios = [x.strip() for x in request.form.get("patrimonios","").splitlines() if x.strip()]
    if qtd < 1 or (tipo == "INDIVIDUAL" and len(patrimonios) != qtd):
        flash("Quantidade inválida ou número de patrimônios diferente da quantidade.", "erro")
        return redirect(url_for("equipamentos"))
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""INSERT INTO equipamentos(id_categoria,nome,descricao,tipo_controle,
                    quantidade_total,quantidade_disponivel) VALUES(%s,%s,%s,%s,%s,%s) RETURNING id_equipamento""",
                    (request.form["id_categoria"],request.form["nome"].strip(),
                     request.form.get("descricao"),tipo,qtd,qtd))
                eid = cur.fetchone()[0]
                if tipo == "INDIVIDUAL":
                    cur.executemany("INSERT INTO unidades_equipamento(id_equipamento,numero_patrimonio) VALUES(%s,%s)",
                                    [(eid,p) for p in patrimonios])
        flash("Equipamento cadastrado.", "sucesso")
    except Exception as exc:
        flash(str(exc), "erro")
    finally:
        conn.close()
    return redirect(url_for("equipamentos"))


@app.route("/usuarios")
def usuarios():
    dados = rows("SELECT id_usuario,nome,email,tipo_usuario,ativo,bloqueado FROM usuarios ORDER BY nome")
    return render_template("usuarios.html", usuarios=dados)


@app.route("/usuarios/novo", methods=["POST"])
def novo_usuario():
    try:
        conn = get_connection()
        with conn:
            with conn.cursor() as cur:
                cur.execute("""INSERT INTO usuarios(nome,email,senha_hash,tipo_usuario)
                    VALUES(%s,%s,'demo-sem-login',%s)""",
                    (request.form["nome"].strip(),request.form["email"].strip().lower(),request.form["tipo_usuario"]))
        conn.close()
        flash("Usuário cadastrado.", "sucesso")
    except Exception as exc:
        flash(str(exc), "erro")
    return redirect(url_for("usuarios"))


@app.route("/emprestimos")
def emprestimos():
    dados = rows("""SELECT em.id_emprestimo,u.nome,em.data_emprestimo,
        em.data_prevista_devolucao,em.data_devolucao,em.status,
        COALESCE(string_agg(e.nome||' ('||i.quantidade||')',', '),'-')
        FROM emprestimos em JOIN usuarios u USING(id_usuario)
        LEFT JOIN itens_emprestimo i USING(id_emprestimo)
        LEFT JOIN equipamentos e USING(id_equipamento)
        GROUP BY em.id_emprestimo,u.nome ORDER BY em.data_emprestimo DESC""")
    return render_template("emprestimos.html", emprestimos=dados)


@app.route("/emprestimos/novo", methods=["GET","POST"])
def novo_emprestimo():
    if request.method == "GET":
        us = rows("SELECT id_usuario,nome,tipo_usuario FROM usuarios WHERE ativo AND NOT bloqueado ORDER BY nome")
        eq = rows("SELECT id_equipamento,equipamento,tipo_controle,quantidade_disponivel FROM equipamentos_disponiveis() WHERE quantidade_disponivel>0")
        return render_template("novo_emprestimo.html", usuarios=us, equipamentos=eq,
                               data_minima=date.today().isoformat(),
                               data_sugerida=(date.today()+timedelta(days=7)).isoformat())
    itens = []
    for eid, in rows("SELECT id_equipamento FROM equipamentos WHERE ativo"):
        valor = request.form.get(f"qtd_{eid}","").strip()
        if valor and int(valor)>0:
            itens.append({"id_equipamento":eid,"quantidade":int(valor)})
    if not itens:
        flash("Selecione ao menos um equipamento.", "erro")
        return redirect(url_for("novo_emprestimo"))
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("CALL efetivar_emprestimo(%s,%s,%s::jsonb,%s)",
                    (request.form["id_usuario"],request.form["data_prevista"],
                     json.dumps(itens),request.form.get("observacao") or None))
        flash("Empréstimo efetivado automaticamente.", "sucesso")
        return redirect(url_for("emprestimos"))
    except Exception as exc:
        flash(f"Empréstimo não realizado: {exc}", "erro")
        return redirect(url_for("novo_emprestimo"))
    finally:
        conn.close()


@app.route("/emprestimos/<int:eid>/devolver", methods=["POST"])
def devolver(eid):
    conn = get_connection()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute("CALL registrar_devolucao(%s)",(eid,))
        flash("Devolução registrada.", "sucesso")
    except Exception as exc:
        flash(str(exc), "erro")
    finally:
        conn.close()
    return redirect(url_for("emprestimos"))


@app.route("/historico")
def historico():
    us = rows("SELECT id_usuario,nome FROM usuarios ORDER BY nome")
    uid = request.args.get("usuario",type=int)
    dados = rows("SELECT * FROM historico_usuario(%s)",(uid,)) if uid else []
    return render_template("historico.html",usuarios=us,dados=dados,usuario_selecionado=uid)


if __name__ == "__main__":
    app.run(debug=True)
