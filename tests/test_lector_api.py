import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "api"))
import lector_api as la  # noqa: E402

# Texto ficticio: ninguna publicación real.
PAGS = [f"Página {n} del diario de prueba.\nACUERDO de prueba número {n} por el que se dispone algo.\n"
        f"El plazo vence el día {n} del mes.\nÚltima línea de la página {n}." for n in range(1, 8)]
USO = {"modelo": "prueba", "entrada": 1000, "salida": 200, "costo_usd": 0.004}


def montar(tmp: Path, paginas=PAGS, ocr=None, sin_texto=(), paginas_ocr=(), ya=False, anexo=False) -> Path:
    dest = tmp / "fuentes" / "2026-01-06"
    (dest / "dof" / "raw").mkdir(parents=True)
    (dest / "dof" / "raw" / "05012026-MAT.txt").write_text("\f".join(paginas) + "\f", encoding="utf-8")
    if ocr:
        (dest / "dof" / "raw" / "05012026-MAT.ocr.txt").write_text(
            "".join(f"=== PAGINA {n} (OCR) ===\n{t}\n" for n, t in ocr.items()), encoding="utf-8")
    anexos = []
    if anexo:
        (dest / "dof" / "anexos").mkdir()
        (dest / "dof" / "anexos" / "anexo1.txt").write_text("Anexo de prueba, única página.\nFin del anexo.\f", encoding="utf-8")
        anexos = [{"url": "https://dof.gob.mx/2026/X/anexo1.pdf", "archivo": "anexo1.pdf", "sha256": "b" * 64, "paginas": 1,
                   "paginas_sin_texto": [], "paginas_ocr": [], "necesita_ocr": False}]
    inv = {"ediciones": [{"fecha": "2026-01-05", "edicion": "MAT", "numero": "3/2026", "pdf": "05012026-MAT.pdf",
                          "sha256": "a" * 64, "paginas_reales": len(paginas), "paginas_declaradas": len(paginas),
                          "ok_paginas": True, "paginas_sin_texto": list(sin_texto), "paginas_ocr": list(paginas_ocr),
                          "ya_reportada": ya, "anexos": anexos,
                          "notas": [{"codigo": "5700001", "titulo": "ACUERDO de prueba uno", "organismo": "SECRETARIA DE PRUEBA",
                                     "url": "https://dof.gob.mx/nota_detalle.php?codigo=5700001&fecha=05/01/2026"},
                                    {"codigo": "5700002", "titulo": "AVISO de prueba dos", "organismo": "BANCO DE PRUEBA",
                                     "url": "https://dof.gob.mx/nota_detalle.php?codigo=5700002&fecha=05/01/2026"}]}],
           "errores": []}
    (dest / "dof" / "inventario.json").write_text(json.dumps(inv), encoding="utf-8")
    return dest


def pub(codigo, ini, fin, citas):
    return {"codigo": codigo, "titulo": "ACUERDO de prueba", "organismo": "SECRETARIA DE PRUEBA", "pagina_inicio": ini,
            "pagina_fin": fin, "completa_en_bloque": True, "tipo": "acuerdo", "resumen": "Dispone algo.",
            "sujetos_obligados": "no consta", "plazos": "día del mes", "vigencia": "no consta", "transitorios": "no consta",
            "efectos": "no consta", "materias": ["fiscal"], "relevancia": "media", "citas": citas}


def lector_bueno(codigos=("5700001", "5700002")):
    def f(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            return "## Candidatas a la tabla del reporte\n\n### 5700001 · ACUERDO de prueba.", USO
        cuerpo = usuario.split("Bloque:\n", 1)[1]
        nums = [int(x) for x in __import__("re").findall(r"<<<PÁGINA (\d+)>>>", cuerpo)]
        return {"ultima_linea": la.ultima_linea_real(cuerpo),
                "publicaciones": [pub(c, nums[0], nums[-1], [f"El plazo vence el día {nums[0]} del mes."]) for c in codigos]}, USO
    return f


def test_bloques_cubren_todo_sin_huecos(tmp_path):
    dest = montar(tmp_path)
    docs, problemas = la.universo(dest)
    bloques, sin = la.bloques_de(docs[0], 3)
    assert [(b["ini"], b["fin"]) for b in bloques] == [(1, 3), (4, 6), (7, 7)]
    assert not sin and not problemas
    assert all(f"<<<PÁGINA {n}>>>" in "".join(b["texto"] for b in bloques) for n in range(1, 8))


def test_ya_reportada_no_se_lee(tmp_path):
    docs, _ = la.universo(montar(tmp_path, ya=True))
    assert docs == []


def test_ocr_se_agrega_y_pagina_sin_ocr_queda_pendiente(tmp_path):
    pags = PAGS[:2] + ["  "] + [" "]
    dest = montar(tmp_path, paginas=pags, ocr={3: "Texto reconocido de la página tres por OCR."}, sin_texto=[3, 4], paginas_ocr=[3, 4])
    docs, _ = la.universo(dest)
    bloques, sin = la.bloques_de(docs[0], 10)
    assert "Texto reconocido de la página tres" in bloques[0]["texto"]
    assert sin == [4]


def test_pagina_en_blanco_con_ocr_vacio_cuenta_como_leida(tmp_path):
    dest = montar(tmp_path, paginas=PAGS[:2] + [" "], ocr={3: ""}, sin_texto=[3], paginas_ocr=[3])
    docs, _ = la.universo(dest)
    assert la.bloques_de(docs[0], 10)[1] == []


def test_corrida_integra(tmp_path, monkeypatch):
    dest = montar(tmp_path, anexo=True)
    monkeypatch.setattr(la, "llamar", lector_bueno())
    est = la.correr(dest, False, 8, 3, 2, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques"] == 4 and est["paginas"] == 8
    assert est["titulos_del_indice_sin_nota"] == 0
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert "Estado: INTEGRO" in pre and "codigo=5700001" in pre
    assert len(list((dest / "notas").glob("*_p*.json"))) == 4
    assert json.loads((dest / "ESTADO_API.json").read_text())["costo_usd"] > 0


def test_ultima_linea_falsa_deja_parcial(tmp_path, monkeypatch):
    dest = montar(tmp_path)

    def malo(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            return "texto", USO
        return {"ultima_linea": "Esta línea no existe en el bloque de ninguna manera.",
                "publicaciones": [pub("5700001", 1, 7, ["El plazo vence el día 1 del mes."])]}, USO
    monkeypatch.setattr(la, "llamar", malo)
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "PARCIAL" and "ULTIMA_LINEA_NO_COINCIDE" in est["bloques_con_problema"][0]
    assert est["llamadas"] == 3  # dos intentos de lectura y la síntesis
    assert est["costo_lectura_usd"] == 0.008  # los dos intentos se cobran
    assert "Estado: PARCIAL" in (dest / "notas" / "PRELIMINAR_API.md").read_text()


def test_citas_y_codigos_inventados_se_quitan(tmp_path):
    dest = montar(tmp_path)
    docs, _ = la.universo(dest)
    blq = la.bloques_de(docs[0], 10)[0][0]
    resp = {"ultima_linea": la.ultima_linea_real(blq["texto"]),
            "publicaciones": [pub("9999999", 1, 99, ["El plazo vence el día 1 del mes.", "Frase que el modelo inventó y no está."])]}
    nota = la.comprobar(docs[0], blq, resp)
    p = nota["publicaciones"][0]
    assert p["codigo"] == "" and p["citas"] == ["El plazo vence el día 1 del mes."] and p["citas_no_localizadas"] == 1
    assert (p["pagina_inicio"], p["pagina_fin"]) == (1, 7) and len(nota["avisos"]) == 3 and nota["estado"] == "INTEGRO"


def test_indice_sin_nota_se_reporta(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    monkeypatch.setattr(la, "llamar", lector_bueno(codigos=("5700001",)))
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["titulos_del_indice_sin_nota"] == 1
    assert "5700002 · AVISO de prueba dos" in (dest / "notas" / "PRELIMINAR_API.md").read_text()


def test_tope_de_gasto_detiene_y_deja_parcial(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    monkeypatch.setattr(la, "llamar", lector_bueno())
    est = la.correr(dest, False, 0.0001, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "PARCIAL" and est["llamadas"] == 0 and est["costo_usd"] == 0
    assert all("SIN_LEER_TOPE_DE_GASTO" in m for m in est["bloques_con_problema"])


def test_reanudar_no_vuelve_a_pagar(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    monkeypatch.setattr(la, "llamar", lector_bueno())
    la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["bloques_reutilizados"] == 3 and est["llamadas"] == 0 and est["costo_usd"] == 0  # ni lectura ni síntesis
    assert est["sintesis"].startswith("ok (la de la corrida anterior") and est["estado"] == "INTEGRO"
    assert "## Inventario por edición" in (dest / "notas" / "PRELIMINAR_API.md").read_text()


def test_seco_no_llama(tmp_path, monkeypatch):
    dest = montar(tmp_path)

    def nunca(*a, **k):
        raise AssertionError("no debe llamar")
    monkeypatch.setattr(la, "llamar", nunca)
    est = la.correr(dest, True, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "SECO" and est["bloques"] == 3 and not (dest / "ESTADO_API.json").exists()


def test_error_de_fuentes_impide_integro(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    inv = json.loads((dest / "dof" / "inventario.json").read_text())
    inv["errores"] = [{"fecha": "2026-01-05", "edicion": "VES", "paso": "pdf", "error": "no bajó"}]
    (dest / "dof" / "inventario.json").write_text(json.dumps(inv))
    monkeypatch.setattr(la, "llamar", lector_bueno())
    assert la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")["estado"] == "PARCIAL"


# ---------------------------------------------------------------- segunda versión: lo que enseñó la primera corrida real

def test_lineas_finales_toleran_numero_de_pagina_y_ocr():
    texto = "<<<PÁGINA 17>>>\nARTÍCULO 9. Texto final del lineamiento de prueba.\nLic. Nombre Ficticio Maza\n17\n"
    assert la.coincide_final("17", texto)                                   # el número de página es la última línea
    assert la.coincide_final("Lic. Nombre Ficticio Maza", texto)            # la última línea «con letras»
    assert la.coincide_final("ARTICULO 9. Texto final del lineamiento de prueba", texto)   # OCR corregido al copiar
    assert not la.coincide_final("18", texto)                               # una línea corta debe ser idéntica
    assert not la.coincide_final("7", texto)                                # «7» está dentro de «17», pero no es la línea
    assert not la.coincide_final("Una línea que no está en el final del bloque.", texto)
    assert not la.coincide_final("", texto) and la.coincide_final("", "<<<PÁGINA 1>>>\n")


def test_ultima_pagina_en_blanco_vale_su_marcador():
    # Última página en blanco (el OCR corrió y no reconoció nada): solo queda su marcador.
    texto = ("<<<PÁGINA 41>>>\nREGLAS de prueba del programa ficticio.\nFirma de la dependencia ficticia\nXY ZW\n"
             "<<<PÁGINA 42>>>\n")
    assert la.coincide_final("<<<PÁGINA 42>>>", texto)                     # su marcador es la última línea con texto
    assert la.coincide_final("  <<<PÁGINA 42>>>  ", texto)                 # con espacios alrededor
    assert la.coincide_final("XY ZW", texto)                               # la última línea de la página anterior, como hoy
    assert la.coincide_final("<<<PÁGINA 42>>>", texto[:-1] + "  \n \n")    # en blanco aunque traiga espacios
    assert not la.coincide_final("<<<PÁGINA 41>>>", texto)                 # el marcador de una página anterior
    assert not la.coincide_final("<<<PÁGINA 43>>>", texto)                 # un marcador con otro número
    assert not la.coincide_final("<<<PÁGINA 4>>>", texto)
    con_texto = texto + "Texto de la última página.\n"
    assert not la.coincide_final("<<<PÁGINA 42>>>", con_texto)             # la última página sí tiene texto


def test_un_bloque_con_error_no_tumba_la_corrida(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    bueno = lector_bueno()

    def a_veces(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is not None and "Páginas 4 a 6" in usuario:
            raise la.ErrorAPI("HTTP 500 api_error", uso=None)
        return bueno(modelo, sistema, usuario, esquema, max_tokens)
    monkeypatch.setattr(la, "llamar", a_veces)
    est = la.correr(dest, False, 8, 3, 2, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "PARCIAL" and est["bloques_con_problema"] == ["05012026-MAT p. 4-6: ERROR_API"]
    assert json.loads((dest / "ESTADO_API.json").read_text())["bloques_integros"] == 2
    assert "ERROR_API" in (dest / "notas" / "05012026-MAT_p0004-0006.md").read_text()
    assert "Bloque con problema: 05012026-MAT p. 4-6" in (dest / "notas" / "PRELIMINAR_API.md").read_text()


def test_respuesta_cortada_parte_el_bloque_y_cobra(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    bueno, vistos = lector_bueno(), []

    def corta(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is not None:
            vistos.append(usuario.split("Páginas ", 1)[1].split(" de ", 1)[0])
            if "Páginas 1 a 7" in usuario:
                raise la.ErrorAPI("respuesta cortada por max_tokens", uso=dict(USO), corte=True)
        return bueno(modelo, sistema, usuario, esquema, max_tokens)
    monkeypatch.setattr(la, "llamar", corta)
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques"] == 1 and est["bloques_leidos"] == 2 and est["bloques_divididos"] == 1
    assert vistos == ["1 a 7", "1 a 3", "4 a 7"]
    assert est["costo_lectura_usd"] == 0.012  # la respuesta cortada también se cobró
    assert json.loads((dest / "notas" / "05012026-MAT_p0001-0007.json").read_text())["estado"] == "DIVIDIDO"
    # Al reanudar no se vuelve a pagar ni el bloque cortado ni sus mitades.
    vistos.clear()
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert vistos == [] and est["bloques_reutilizados"] == 2 and est["estado"] == "INTEGRO"


def test_bloque_de_una_pagina_cortado_queda_con_problema(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=PAGS[:1])

    def corta(modelo, sistema, usuario, esquema, max_tokens):
        raise la.ErrorAPI("respuesta cortada por max_tokens", uso=dict(USO), corte=True)
    monkeypatch.setattr(la, "llamar", corta)
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "PARCIAL" and "ERROR_API" in est["bloques_con_problema"][0]


def test_revalida_nota_anterior_sin_volver_a_llamar(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=PAGS[:2] + ["Página 3.\nACUERDO de prueba número 3.\nLic. Nombre Ficticio\n3"])
    docs, _ = la.universo(dest)
    blq = la.bloques_de(docs[0], 10)[0][0]
    vieja = la.comprobar(docs[0], blq, {"ultima_linea": "3", "publicaciones": [pub("5700001", 1, 3, []), pub("5700002", 1, 3, [])]})
    assert vieja["estado"] == "INTEGRO"
    vieja.update({"estado": "ULTIMA_LINEA_NO_COINCIDE", "ultima_linea_ok": False})  # como la dejó la primera versión
    (dest / "notas").mkdir()
    (dest / "notas" / "05012026-MAT_p0001-0003.json").write_text(json.dumps(vieja))
    llamadas = []

    def solo_sintesis(modelo, sistema, usuario, esquema, max_tokens):
        llamadas.append(esquema is None)
        assert esquema is None, "no debe releer el bloque"
        return "## Candidatas a la tabla del reporte", USO
    monkeypatch.setattr(la, "llamar", solo_sintesis)
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques_reutilizados"] == 1 and llamadas == [True]


def test_bloque_con_texto_y_sin_publicaciones_no_es_integro(tmp_path):
    dest = montar(tmp_path, paginas=["Texto largo de prueba con un acuerdo. " * 20 + "\nÚltima línea real del bloque."])
    docs, _ = la.universo(dest)
    blq = la.bloques_de(docs[0], 10)[0][0]
    nota = la.comprobar(docs[0], blq, {"ultima_linea": "Última línea real del bloque.", "publicaciones": []})
    assert nota["estado"] == "SIN_PUBLICACIONES" and nota["paginas_sin_nota"] == [1]


def test_inventario_y_pendientes_los_arma_el_codigo(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    recibido = []

    def lector(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            recibido.append(usuario)
            return "## Candidatas a la tabla del reporte\n\n- 5700001: algo.", USO
        cuerpo = usuario.split("Bloque:\n", 1)[1]
        nums = [int(x) for x in __import__("re").findall(r"<<<PÁGINA (\d+)>>>", cuerpo)]
        nada = dict(pub("5700002", nums[-1], nums[-1], []), relevancia="ninguna", titulo="AVISO sin importancia")
        return {"ultima_linea": la.ultima_linea_real(cuerpo), "publicaciones": [pub("5700001", nums[0], nums[-1], []), nada]}, USO
    monkeypatch.setattr(la, "llamar", lector)
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert est["estado"] == "INTEGRO" and len(recibido) == 1
    assert "AVISO sin importancia" not in recibido[0] and "5700001" in recibido[0]   # lo «ninguna» no viaja al redactor
    assert "- 5700001 · SECRETARIA DE PRUEBA · ACUERDO de prueba · p. 1-7 · media (fiscal)" in pre   # una nota partida en 3 bloques, unida
    assert "- 5700002 · SECRETARIA DE PRUEBA · AVISO sin importancia · p. 3-7 · ninguna" in pre
    assert pre.index("## Por verificar en el cierre") < pre.index("## Candidatas") < pre.index("## Inventario por edición")


def lote_falso(responder, estado="terminado"):
    """Sustituto de leer_por_lote: `responder(custom_id, params)` devuelve el resultado de cada petición (o None)."""
    def f(peticiones, espera_s):
        res = {}
        for q in peticiones:
            r = responder(q["custom_id"], q["params"])
            if r is not None:
                res[q["custom_id"]] = r
        return res, {"id": "msgbatch_prueba", "estado": estado, "pedidos": len(peticiones), "segundos": 1}
    return f


def mensaje_de(params, **cambios):
    usuario = params["messages"][0]["content"]
    obj, _ = lector_bueno()("m", "", usuario, {"x": 1}, 1)
    obj.update(cambios)
    return {"type": "succeeded", "message": {"model": "claude-sonnet-5-5", "stop_reason": "end_turn",
                                             "content": [{"type": "text", "text": json.dumps(obj)}],
                                             "usage": {"input_tokens": 1000, "output_tokens": 200}}}


def solo_sintesis_directa(contador):
    def f(modelo, sistema, usuario, esquema, max_tokens):
        contador.append("síntesis" if esquema is None else usuario.split("Páginas ", 1)[1].split(" de ", 1)[0])
        return lector_bueno()(modelo, sistema, usuario, esquema, max_tokens)
    return f


def test_lote_lee_todo_a_mitad_de_precio(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    directas = []
    monkeypatch.setattr(la, "leer_por_lote", lote_falso(lambda cid, params: mensaje_de(params)))
    monkeypatch.setattr(la, "llamar", solo_sintesis_directa(directas))
    est = la.correr(dest, False, 8, 3, 2, "claude-sonnet-5-5", "claude-opus-5-5", lote=True)
    assert est["estado"] == "INTEGRO" and est["bloques_por_lote"] == 3 and est["bloques_directos"] == 0
    assert directas == ["síntesis"] and est["lote"]["estado"] == "terminado"
    # 1 000 de entrada y 200 de salida con Sonnet (2 y 10 USD por millón) = 0.004; en lote, la mitad.
    assert est["costo_lectura_usd"] == round(3 * 0.002, 4)
    assert json.loads((dest / "notas" / "05012026-MAT_p0001-0003.json").read_text())["uso"]["via"] == "lote"


def test_lote_lo_que_falla_se_repite_con_llamada_directa(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    directas = []

    def responder(cid, params):
        usuario = params["messages"][0]["content"]
        if "Páginas 1 a 3" in usuario:
            return {"type": "errored", "error": {"type": "api_error"}}
        if "Páginas 4 a 6" in usuario:
            return mensaje_de(params, ultima_linea="Una línea que no está en el bloque para nada.")
        return None  # cancelada: no vino en los resultados
    monkeypatch.setattr(la, "leer_por_lote", lote_falso(responder, "cancelado_por_tiempo"))
    monkeypatch.setattr(la, "llamar", solo_sintesis_directa(directas))
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5", lote=True)
    assert est["estado"] == "INTEGRO" and sorted(directas) == ["1 a 3", "4 a 6", "7 a 7", "síntesis"]
    assert est["bloques_directos"] == 3 and est["bloques_por_lote"] == 1
    assert json.loads((dest / "notas" / "05012026-MAT_p0004-0006.json").read_text())["uso"]["via"] == "lote y directo"


def test_lote_respuesta_cortada_se_parte(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    directas = []

    def responder(cid, params):
        if "Páginas 1 a 3" in params["messages"][0]["content"]:
            return {"type": "succeeded", "message": {"stop_reason": "max_tokens", "content": [{"type": "text", "text": "{"}],
                                                     "usage": {"input_tokens": 1000, "output_tokens": 16000}}}
        return mensaje_de(params)
    monkeypatch.setattr(la, "leer_por_lote", lote_falso(responder))
    monkeypatch.setattr(la, "llamar", solo_sintesis_directa(directas))
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5", lote=True)
    assert est["estado"] == "INTEGRO" and sorted(directas) == ["1 a 1", "2 a 3", "síntesis"]
    assert est["bloques_leidos"] == 4 and est["bloques_divididos"] == 1


def test_lote_incierto_no_se_paga_dos_veces(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    directas = []
    monkeypatch.setattr(la, "leer_por_lote", lote_falso(lambda cid, params: None, "sin_terminar"))
    monkeypatch.setattr(la, "llamar", solo_sintesis_directa(directas))
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5", lote=True)
    assert est["estado"] == "PARCIAL" and directas == [] and est["costo_usd"] == 0
    assert all("LOTE_SIN_TERMINAR" in m for m in est["bloques_con_problema"])


def test_lote_no_creado_cae_a_llamadas_directas(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    directas = []
    monkeypatch.setattr(la, "leer_por_lote", lote_falso(lambda cid, params: None, "no_creado: HTTP 400"))
    monkeypatch.setattr(la, "llamar", solo_sintesis_directa(directas))
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5", lote=True)
    assert est["estado"] == "INTEGRO" and len(directas) == 4 and est["bloques_directos"] == 3


class RedFalsa:
    """Sustituto de _http para probar leer_por_lote sin red."""

    def __init__(self, estados, crear=None, resultados=""):
        self.estados, self.crear, self.resultados, self.pedidos = list(estados), crear, resultados, []

    def __call__(self, metodo, url, cuerpo=None, esperas=(0,), reintentar_red=True):
        self.pedidos.append((metodo, url.replace(la.API_LOTES, "")))
        if metodo == "POST" and url == la.API_LOTES:
            if isinstance(self.crear, Exception):
                raise self.crear
            return json.dumps({"id": "msgbatch_1", "processing_status": "in_progress"}).encode()
        if url.endswith("/cancel"):
            return b"{}"
        if url.endswith("/results"):
            return self.resultados.encode()
        if "?limit=" in url:
            return json.dumps({"data": []}).encode()
        est = self.estados.pop(0) if len(self.estados) > 1 else self.estados[0]
        return json.dumps({"id": "msgbatch_1", "processing_status": est}).encode()


def test_leer_por_lote_espera_y_trae_resultados(monkeypatch):
    red = RedFalsa(["in_progress", "ended"], resultados='{"custom_id":"a-0000","result":{"type":"succeeded","message":{}}}\nbasura\n')
    monkeypatch.setattr(la, "_http", red)
    monkeypatch.setattr(la, "PAUSA_LOTE", 0)
    res, info = la.leer_por_lote([{"custom_id": "a-0000", "params": {}}], 60)
    assert info["estado"] == "terminado" and info["id"] == "msgbatch_1" and res["a-0000"]["type"] == "succeeded"
    assert ("POST", "/msgbatch_1/cancel") not in red.pedidos


def test_leer_por_lote_cancela_al_vencer_el_plazo(monkeypatch):
    red = RedFalsa(["in_progress", "canceling", "ended"], resultados='{"custom_id":"a-0000","result":{"type":"canceled"}}')
    monkeypatch.setattr(la, "_http", red)
    monkeypatch.setattr(la, "PAUSA_LOTE", 0)
    res, info = la.leer_por_lote([{"custom_id": "a-0000", "params": {}}], 0)
    assert info["estado"] == "cancelado_por_tiempo" and ("POST", "/msgbatch_1/cancel") in red.pedidos
    assert res["a-0000"]["type"] == "canceled"


def test_leer_por_lote_rechazo_claro_es_no_creado_y_fallo_ambiguo_no(monkeypatch):
    monkeypatch.setattr(la, "PAUSA_LOTE", 0)
    monkeypatch.setattr(la, "_http", RedFalsa(["ended"], crear=la.ErrorAPI("HTTP 400 invalid_request_error", codigo=400)))
    assert la.leer_por_lote([{"custom_id": "a", "params": {}}], 60)[1]["estado"].startswith("no_creado")
    # Sin respuesta al crear y sin lote reciente en la lista: tampoco existe.
    monkeypatch.setattr(la, "_http", RedFalsa(["ended"], crear=la.ErrorAPI("sin respuesta: TimeoutError", codigo=-1)))
    assert la.leer_por_lote([{"custom_id": "a", "params": {}}], 60)[1]["estado"].startswith("no_creado")

    def sin_red(metodo, url, cuerpo=None, esperas=(0,), reintentar_red=True):
        raise la.ErrorAPI("sin respuesta: TimeoutError", codigo=-1)
    monkeypatch.setattr(la, "_http", sin_red)
    assert la.leer_por_lote([{"custom_id": "a", "params": {}}], 60)[1]["estado"].startswith("incierto")


def test_interpretar_cobra_aunque_falle():
    msg = {"stop_reason": "max_tokens", "content": [{"type": "text", "text": "{"}], "usage": {"input_tokens": 1_000_000, "output_tokens": 0}}
    try:
        la.interpretar(msg, "claude-sonnet-5-5", {"x": 1}, la.DESCUENTO_LOTE)
        raise AssertionError("debió fallar")
    except la.ErrorAPI as e:
        assert e.corte and e.uso["costo_usd"] == 1.0  # 2 USD por millón, a mitad de precio


def test_error_inesperado_deja_estado_y_no_revienta(tmp_path, monkeypatch, capsys):
    dest = montar(tmp_path)

    def roto(*a, **k):
        raise RuntimeError("detalle interno que no debe imprimirse")
    monkeypatch.setattr(la, "universo", roto)
    assert la.main(["lector_api.py", str(dest), "--sin-lote"]) == 1
    assert json.loads((dest / "ESTADO_API.json").read_text())["estado"] == "ERROR_INTERNO"
    assert "detalle interno" not in capsys.readouterr().out


def test_paginas_que_ninguna_nota_cubre_impiden_integro(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    partir_real = la.partir

    def corta(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is not None and "Páginas 1 a 7" in usuario:
            raise la.ErrorAPI("respuesta cortada por max_tokens", uso=dict(USO), corte=True)
        return lector_bueno()(modelo, sistema, usuario, esquema, max_tokens)
    monkeypatch.setattr(la, "llamar", corta)
    monkeypatch.setattr(la, "partir", lambda b: partir_real(b)[:1])  # defecto simulado: se pierde la segunda mitad
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "PARCIAL" and est["bloques_con_problema"] == ["05012026-MAT p. 4-7: SIN_NOTA"]


def test_trozo_de_continuacion_hereda_el_codigo_del_bloque_anterior():
    def nota(ini, fin, pubs):
        return {"doc": "05012026-MAT", "ini": ini, "fin": fin, "estado": "INTEGRO", "publicaciones": pubs}
    abierta = dict(pub("5700001", 1, 3, []), completa_en_bloque=False)
    sigue = dict(pub("", 4, 6, []), completa_en_bloque=False, titulo="No consta: continuación de una tabla")
    edicto = dict(pub("", 7, 7, []), titulo="Edicto de prueba")                      # completo y sin código: no hereda
    originales = [nota(1, 3, [abierta]), nota(4, 6, [sigue]), nota(7, 7, [edicto])]
    nuevas, cuantos = la.heredar_codigos(originales)
    assert cuantos == 1 and [p["codigo"] for n in nuevas for p in n["publicaciones"]] == ["5700001", "5700001", ""]
    assert nuevas[1]["publicaciones"][0]["codigo_heredado"] and sigue["codigo"] == ""   # la nota original no se toca
    assert [(g["codigo"], g["ini"], g["fin"], g["titulo"]) for g in la.agrupar(nuevas)] == \
        [("5700001", 1, 6, "ACUERDO de prueba"), ("", 7, 7, "Edicto de prueba")]
    # Si el bloque anterior cerró su última publicación, o hay un hueco de páginas, nadie hereda.
    assert la.heredar_codigos([nota(1, 3, [pub("5700001", 1, 3, [])]), nota(4, 6, [sigue])])[1] == 0
    assert la.heredar_codigos([nota(1, 3, [abierta]), nota(5, 6, [dict(sigue, pagina_inicio=5)])])[1] == 0


def test_sintesis_por_grupos_se_une_en_dos_secciones():
    partes = ["## Candidatas a la tabla del reporte\n\n### 5700001 · Uno\nTexto uno.\n\n## Avisos secundarios para la guía\n- 5700002: tipo de cambio.",
              "## Candidatas a la tabla del reporte\n\n### 5700003 · Tres\nTexto tres.",
              "## Avisos secundarios para la guía\n- 5700004: tasas."]
    texto = la.unir_sintesis(partes)
    assert texto.count("## Candidatas a la tabla del reporte") == 1 and texto.count("## Avisos secundarios para la guía") == 1
    assert texto.index("### 5700001") < texto.index("### 5700003") < texto.index("## Avisos secundarios") < texto.index("5700002") < texto.index("5700004")
    assert la.unir_sintesis([]) == ""


def test_sintesis_descarta_las_afirmaciones_de_ausencia_de_cada_grupo():
    # Cada grupo ve solo una parte de las notas: lo que dice que «no hay» vale para su grupo, no para la entrega.
    partes = [
        "## Candidatas a la tabla del reporte\n\nNinguna nota de la edición MAT 3/2026 (5 de enero de 2026) trae relevancia alta o media "
        "en fiscal, PLD, administrativo o amparo.\n\n## Avisos secundarios para la guía\n"
        "- Indicadores periódicos: las notas de esta edición no incluyen tipo de cambio, tasas, UDIS, INPC ni cuotas o estímulos semanales.\n"
        "- 5700010 · Aviso de prueba de relevancia baja (MAT, p. 4).",
        "## Candidatas a la tabla del reporte\n\n### 5700011 · Reglas de prueba (MAT 3/2026, pp. 5-6)\n"
        "Modifica una regla ficticia. La nota no indica fecha de entrada en vigor y, sobre transitorios, no consta. "
        "Ninguna disposición de la nota fija plazo.\n\n- «cita de prueba» (p. 5)\n\n## Avisos secundarios para la guía\n"
        "- 5700012 · Tipo de cambio de prueba (MAT, p. 7).\n- 5700013 · Tasa de prueba (MAT, p. 7); vigencia: no consta.",
        "## Avisos secundarios para la guía\n- **Indicadores periódicos:** las notas de esta edición no reportan indicadores de rutina.\n"
        "- Sin indicadores periódicos en esta parte.\n- No hay otras publicaciones de relevancia baja.",
        "## Candidatas a la tabla del reporte\n\nNo hay candidatas en este grupo. \n\n## Avisos secundarios para la guía\n\n"
        "Las notas recibidas no traen avisos\nde relevancia baja.",
    ]
    texto = la.unir_sintesis(partes)
    for falso in ("Ninguna nota", "no incluyen", "no reportan", "Sin indicadores", "No hay", "no traen", "Indicadores periódicos"):
        assert falso not in texto, falso
    for codigo in ("5700010", "### 5700011", "5700012", "5700013", "«cita de prueba»"):
        assert codigo in texto, codigo
    # Lo que la nota dice de sí misma («no consta», «no indica») es un dato de la ficha y se conserva.
    assert "no indica fecha de entrada en vigor" in texto and "sobre transitorios, no consta" in texto
    assert "Ninguna disposición de la nota fija plazo." in texto and "vigencia: no consta." in texto
    assert texto.count("## Candidatas a la tabla del reporte") == 1 and texto.count("## Avisos secundarios para la guía") == 1
    # Si un grupo arranca con la ausencia y sigue con una entrada en el mismo renglón, solo se va la frase de ausencia.
    mixto = la.unir_sintesis(["## Avisos secundarios para la guía\n- Indicadores periódicos: no hay en esta edición. 5700014 · UDIS de prueba (MAT, p. 8)."])
    assert "no hay" not in mixto and "- 5700014 · UDIS de prueba (MAT, p. 8)." in mixto
    # Una sección que queda vacía tras filtrar no imprime su encabezado.
    solo = la.unir_sintesis(["## Candidatas a la tabla del reporte\n\nNinguna nota trae relevancia alta o media.\n\n"
                             "## Avisos secundarios para la guía\n- 5700015 · Aviso de prueba (MAT, p. 9)."])
    assert "Candidatas" not in solo and solo.startswith("## Avisos secundarios para la guía") and "5700015" in solo
    assert la.unir_sintesis(["## Candidatas a la tabla del reporte\n\nNinguna nota trae relevancia alta o media.\n\n"
                             "## Avisos secundarios para la guía\n- Indicadores periódicos: ninguno."]) == ""
    assert "nunca escribas" in la.S_SINTESIS and "solo una parte" in la.S_SINTESIS
    # El filtro es conservador: frases de una ficha que se parecen, pero hablan de la nota, quedan intactas.
    for dato in ("La nota no indica vigencia. No consta fecha de publicación de las reglas.", "Ningún transitorio fija plazo.",
                 "Sin transitorios en la nota. Entra en vigor al día siguiente.", "No hay plazo expreso en la nota; revisar el artículo 3.",
                 "Esta parte de la regla no incluye a los contribuyentes del régimen de prueba.",
                 "- Indicadores periódicos: 5700016 tipo de cambio de prueba; 5700017 tasa de prueba."):
        assert la.sin_ausencias(dato) == dato, dato


def test_material_va_por_publicacion_y_en_grupos_pequenos():
    def nota(ini, fin, pubs):
        return {"doc": "05012026-MAT", "ini": ini, "fin": fin, "estado": "INTEGRO", "publicaciones": pubs}
    doc = {"id": "05012026-MAT", "tipo": "edicion", "fecha": "2026-01-05", "edicion": "MAT", "numero": "3/2026"}
    notas = [nota(1, 3, [dict(pub("5700001", 1, 3, ["cita uno"]), completa_en_bloque=False)]),
             nota(4, 6, [pub("5700001", 4, 5, []), dict(pub("5700002", 6, 6, []), relevancia="baja"),
                         dict(pub("", 6, 6, []), relevancia="ninguna")])]
    unidades = la.material_sintesis([doc], {"05012026-MAT": notas})
    assert [(u["codigo"], len(u["trozos"])) for u in unidades] == [("5700001", 2), ("5700002", 1)]   # los trozos de una nota viajan juntos
    assert "citas" in unidades[0]["trozos"][0] and "citas" not in unidades[1]["trozos"][0]             # lo «baja» va abreviado
    assert [len(g) for g in la.en_grupos(unidades, maximo=10)] == [1, 1] and len(la.en_grupos(unidades)) == 1


def test_sintesis_cortada_se_redacta_en_mitades(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    bueno, tamanos = lector_bueno(), []

    def redactor(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is not None:
            return bueno(modelo, sistema, usuario, esquema, max_tokens)
        n = len(json.loads(usuario.split("\n", 1)[1]))
        tamanos.append(n)
        if n > 1:
            raise la.ErrorAPI("respuesta cortada por max_tokens", uso=dict(USO), corte=True, parcial="## Candidatas a la tabla del reporte\n\nA medias")
        return "## Candidatas a la tabla del reporte\n\n### 570000%d · completa" % len(tamanos), USO
    monkeypatch.setattr(la, "llamar", redactor)
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert tamanos == [2, 1, 1] and est["sintesis"] == "ok" and "A medias" not in pre and pre.count("· completa") == 2
    assert est["costo_sintesis_usd"] == 0.012  # la respuesta cortada también se cobró


# ---------------------------------------------------------------- tablas numéricas con el modelo barato

CIFRAS = "001 002 003 4,512.75 98.10 1,204.33 77.00 5.25\n" * 80   # una página de pura tabla (más de 2 000 cifras)


def lector_de_tablas(vistos, relevancia="ninguna"):
    def f(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            return "## Candidatas a la tabla del reporte\n\n### sin código · tabla", USO
        cuerpo = usuario.split("Bloque:\n", 1)[1]
        nums = [int(x) for x in __import__("re").findall(r"<<<PÁGINA (\d+)>>>", cuerpo)]
        vistos.append((modelo, nums[0], nums[-1]))
        rel = relevancia if modelo == "claude-haiku-5-5" else "media"
        trozo = dict(pub("", nums[0], nums[-1], []), completa_en_bloque=False, relevancia=rel, titulo="No consta: continuación de tabla")
        return {"ultima_linea": la.ultima_linea_real(cuerpo), "publicaciones": [trozo]}, USO
    return f


def test_tabla_numerica_exige_cifras_sin_palabras_normativas_ni_titulos(tmp_path):
    dest = montar(tmp_path, paginas=[CIFRAS, CIFRAS, PAGS[0], CIFRAS + "ARTÍCULO 5. Texto.", CIFRAS[:1500], CIFRAS + "ACUERDO de prueba uno y lo que sigue"])
    doc = la.universo(dest)[0][0]
    bloques = la.bloques_de(doc, 1)[0]
    assert [la.es_tabla_numerica(doc, b) for b in bloques] == [True, True, False, False, False, False]
    assert not la.es_tabla_numerica(doc, la.bloques_de(doc, 3)[0][0])   # basta una página de texto en el bloque
    # Un título del índice oficial dentro del bloque (aunque no traiga palabras normativas) también lo descarta.
    titulo = "TIPO de cambio para solventar obligaciones denominadas en moneda extranjera"
    con_indice = dict(doc, indice=[{"codigo": "5700009", "organismo": "BANCO DE PRUEBA", "titulo": titulo, "url": ""}])
    blq = la._bloque(doc["id"], 1, [CIFRAS * 40 + titulo + " pagaderas en la República"])
    assert la.es_tabla_numerica(doc, blq) and not la.es_tabla_numerica(con_indice, blq)


def test_tablas_van_al_modelo_barato_y_el_texto_al_lector(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[PAGS[0], CIFRAS, CIFRAS])
    vistos = []
    monkeypatch.setattr(la, "llamar", lector_de_tablas(vistos))
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    assert vistos == [("claude-sonnet-5-5", 1, 1), ("claude-haiku-5-5", 2, 2), ("claude-haiku-5-5", 3, 3)]
    assert est["estado"] == "INTEGRO" and est["bloques_tabla_numerica"] == 2 and est["tablas_releidas_con_el_lector"] == 0
    assert json.loads((dest / "notas" / "05012026-MAT_p0002-0002.json").read_text())["uso"]["modelo"] == "prueba"
    # Sin modelo de tablas (o igual al lector), todo lo lee el lector.
    vistos.clear()
    dest2 = montar(tmp_path / "otra", paginas=[PAGS[0], CIFRAS])
    la.correr(dest2, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert {m for m, _, _ in vistos} == {"claude-sonnet-5-5"}


def test_tabla_cuya_nota_trae_algo_mas_la_relee_el_lector(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[CIFRAS])
    vistos = []
    monkeypatch.setattr(la, "llamar", lector_de_tablas(vistos, relevancia="media"))   # el modelo barato ve algo relevante
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    assert vistos == [("claude-haiku-5-5", 1, 1), ("claude-sonnet-5-5", 1, 1)] and est["tablas_releidas_con_el_lector"] == 1
    assert est["estado"] == "INTEGRO" and est["costo_lectura_usd"] == 0.008   # las dos lecturas se cobran


def test_tabla_en_lote_usa_el_modelo_barato_y_se_repite_si_falla(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[PAGS[0], CIFRAS, CIFRAS])
    modelos, vistos = {}, []

    def responder(cid, params):
        usuario = params["messages"][0]["content"]
        modelos[usuario.split("Páginas ", 1)[1].split(" de ", 1)[0]] = params["model"]
        if "Páginas 3 a 3" in usuario:
            return {"type": "errored", "error": {"type": "api_error"}}
        r = mensaje_de(params)
        if params["model"] == "claude-haiku-5-5":
            obj = json.loads(r["message"]["content"][0]["text"])
            obj["publicaciones"] = [dict(obj["publicaciones"][0], relevancia="baja")]
            r["message"]["content"][0]["text"] = json.dumps(obj)
        return r
    monkeypatch.setattr(la, "leer_por_lote", lote_falso(responder))
    monkeypatch.setattr(la, "llamar", lector_de_tablas(vistos))
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", lote=True, m_tablas="claude-haiku-5-5")
    assert modelos == {"1 a 1": "claude-sonnet-5-5", "2 a 2": "claude-haiku-5-5", "3 a 3": "claude-haiku-5-5"}
    assert vistos == [("claude-haiku-5-5", 3, 3)] and est["estado"] == "INTEGRO"   # un error de la API se repite con el mismo modelo
    # 1 000 de entrada y 200 de salida en lote: Sonnet 0.002 y Haiku 0.0001; más la relectura directa de prueba (0.004)
    assert est["costo_lectura_usd"] == round(0.002 + 0.0001 + 0.004, 4)


def test_releer_tablas_vuelve_a_leer_solo_las_pedidas(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[PAGS[0], CIFRAS, CIFRAS])
    vistos = []
    monkeypatch.setattr(la, "llamar", lector_de_tablas(vistos))
    la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    vistos.clear()
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5", releer_tablas=1)
    assert vistos == [("claude-haiku-5-5", 2, 2)] and est["bloques_reutilizados"] == 2 and est["estado"] == "INTEGRO"
    assert est["sintesis"].startswith("ok (la de la corrida anterior")   # las notas no cambiaron de estado: no se paga otra síntesis


def test_la_instruccion_del_lector_lleva_la_escala_de_relevancia(tmp_path):
    # Emi, 26/11/2026: todo lo importante debe estar. Si la escala no se carga, esta prueba detiene la corrida
    # antes de pagar (el workflow corre este archivo) y esa noche lee la suscripción.
    escala = la.escala_relevancia()
    assert len(escala) > 1500 and escala in la.S_LECTOR
    for pieza in ("- alta:", "- media:", "- baja:", "- ninguna:", "elige el más alto", "Presidencia de la República"):
        assert pieza in escala, pieza
    assert {"politica", "social"} <= set(la.E_LECTOR["properties"]["publicaciones"]["items"]["properties"]["materias"]["items"]["enum"])
    estado = la.correr(montar(tmp_path), True, 8.0, 30, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert estado["estado"] == "SECO" and estado["escala_relevancia"] is True


def test_linea_copiada_con_el_principio_cambiado_vale():
    texto = ("<<<PÁGINA 24>>>\nDichos mecanismos deberán respetar las atribuciones en materia de comunicación social de las\n"
             "instituciones participantes y de las unidades administrativas competentes de la Secretaría, así como lo\n"
             "dispuesto en la Ley General de Comunicación Social.\n")
    # El lector copió la penúltima línea con el principio cambiado (caso real del 14/12/2026).
    assert la.coincide_final("aplicables a las unidades administrativas competentes de la Secretaría, así como lo", texto)
    assert not la.coincide_final("Una línea cualquiera que termina distinto, así como lo otro", texto)
    assert not la.coincide_final("otra cosa, así como lo", texto)                     # final común corto: no basta


def test_relectura_peor_no_borra_la_lectura_anterior(tmp_path, monkeypatch):
    dest = montar(tmp_path)
    docs, _ = la.universo(dest)
    blq = la.bloques_de(docs[0], 10)[0][0]
    vieja = la.comprobar(docs[0], blq, {"ultima_linea": "Esta línea no existe en el bloque de ninguna manera.",
                                         "publicaciones": [pub("5700001", 1, 7, []), pub("5700002", 1, 7, [])]})
    assert vieja["estado"] == "ULTIMA_LINEA_NO_COINCIDE" and len(vieja["publicaciones"]) == 2
    (dest / "notas").mkdir()
    (dest / "notas" / "05012026-MAT_p0001-0007.json").write_text(json.dumps(vieja))

    def vacio(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            return "## Candidatas a la tabla del reporte", USO
        return {"ultima_linea": "Otra línea que tampoco existe en el bloque.", "publicaciones": []}, USO
    monkeypatch.setattr(la, "llamar", vacio)
    est = la.correr(dest, False, 8, 10, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    nota = json.loads((dest / "notas" / "05012026-MAT_p0001-0007.json").read_text())
    assert est["estado"] == "PARCIAL" and len(nota["publicaciones"]) == 2   # se conservan las dos publicaciones
    assert est["titulos_del_indice_sin_nota"] == 0


def test_pie_de_la_ultima_pagina_vale_aunque_no_quede_al_final():
    # Caso real del 16/12/2026: tabla de peritos extraída por columnas; el pie queda a media página.
    texto = ("<<<PÁGINA 88>>>\nZepeda Lau Erika\nPágina 88 de 193\n<<<PÁGINA 89>>>\nCorona Gahbler Gerardo\n"
             "P.0067-2018\n\nPágina 89 de 193\n\nUNIDAD DE PERITOS JUDICIALES\n" + "PRIMER CIRCUITO\n(CIUDAD DE MÉXICO)\n" * 6 +
             "TERCER CIRCUITO\n(ESTADO DE JALISCO)\n" * 3)
    assert la.coincide_final("Página 89 de 193", texto)
    assert la.coincide_final("página 89 de 193", texto)
    assert not la.coincide_final("Página 88 de 193", texto)          # pie de una página anterior
    assert not la.coincide_final("Página 89 de 193", texto.replace("Página 89 de 193", ""))  # pie que no está


# --- Bloque de tabla numérica que el lector no anota (caso del 21/12/2026) ---

def bloque_de_tabla(tmp_path, paginas=None, por_bloque=5):
    dest = montar(tmp_path, paginas=paginas or [CIFRAS] * 5)
    doc = la.universo(dest)[0][0]
    return dest, doc, la.bloques_de(doc, por_bloque)[0][0]


def test_tabla_numerica_que_el_lector_no_anota_la_anota_el_control(tmp_path):
    # Continuación sin título de una tabla de cifras: el lector leyó hasta el final y no anotó nada.
    _, doc, blq = bloque_de_tabla(tmp_path)
    assert (blq["ini"], blq["fin"]) == (1, 5) and la.es_tabla_numerica(doc, blq)
    nota = la.comprobar(doc, blq, {"ultima_linea": la.ultima_linea_real(blq["texto"]), "publicaciones": []})
    assert nota["estado"] == "INTEGRO" and nota["ultima_linea_ok"] and nota["paginas_sin_nota"] == []
    assert len(nota["publicaciones"]) == 1
    p = nota["publicaciones"][0]
    assert p["titulo"].startswith("Continuación") and p["codigo"] == "" and p["completa_en_bloque"] is False
    assert (p["pagina_inicio"], p["pagina_fin"]) == (1, 5) and p["relevancia"] == "ninguna" and p["tipo"] == "otro"
    assert p["citas"] == [] and p["citas_no_localizadas"] == 0 and p["vigencia"] == "no consta"
    assert set(la.E_LECTOR["properties"]["publicaciones"]["items"]["required"]) <= set(p)
    assert any("control" in a and "tabla numérica" in a for a in nota["avisos"])
    assert la.tabla_confirmada(nota)
    assert "Avisos del control" in la.nota_md(doc, nota)


def test_sin_publicaciones_sigue_valiendo_para_lo_que_no_es_tabla_pura(tmp_path):
    # Basta una página de texto, una palabra normativa o un título del índice para que no se anote sola.
    for k, paginas in enumerate(([CIFRAS] * 4 + [PAGS[0] * 5], [CIFRAS] * 4 + [CIFRAS + "TRANSITORIOS"],
                                 [CIFRAS] * 4 + [CIFRAS[:1500]])):
        _, doc, blq = bloque_de_tabla(tmp_path / str(k), paginas)
        assert not la.es_tabla_numerica(doc, blq)
        nota = la.comprobar(doc, blq, {"ultima_linea": la.ultima_linea_real(blq["texto"]), "publicaciones": []})
        assert nota["estado"] == "SIN_PUBLICACIONES" and nota["publicaciones"] == [] and nota["paginas_sin_nota"] == [1, 2, 3, 4, 5]
    _, doc, blq = bloque_de_tabla(tmp_path / "indice")
    titulo = "TIPO de cambio para solventar obligaciones denominadas en moneda extranjera"
    con_indice = dict(doc, indice=[{"codigo": "5700009", "organismo": "BANCO DE PRUEBA", "titulo": titulo, "url": ""}])
    blq = la._bloque(doc["id"], 1, [CIFRAS * 40 + titulo])
    nota = la.comprobar(con_indice, blq, {"ultima_linea": la.ultima_linea_real(blq["texto"]), "publicaciones": []})
    assert nota["estado"] == "SIN_PUBLICACIONES" and nota["publicaciones"] == []


def test_tabla_numerica_sin_notas_y_con_ultima_linea_falsa_no_se_anota(tmp_path):
    _, doc, blq = bloque_de_tabla(tmp_path)
    for dicha in ("999 998 997 1.00 2.00 3.00 4.00 5.00 6.00", ""):
        nota = la.comprobar(doc, blq, {"ultima_linea": dicha, "publicaciones": []})
        assert nota["estado"] == "ULTIMA_LINEA_NO_COINCIDE" and nota["publicaciones"] == []
        assert nota["paginas_sin_nota"] == [1, 2, 3, 4, 5]


def lector_que_no_anota_tablas(vistos, trozos_barato=0):
    """El lector anota la página de texto (publicación que queda abierta) y nada en las tablas."""
    def f(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            return "## Candidatas a la tabla del reporte\n\n### 5700001 · ACUERDO de prueba.", USO
        cuerpo = usuario.split("Bloque:\n", 1)[1]
        nums = [int(x) for x in __import__("re").findall(r"<<<PÁGINA (\d+)>>>", cuerpo)]
        vistos.append((modelo, nums[0], nums[-1]))
        pubs = []
        if "ACUERDO" in cuerpo:
            pubs = [dict(pub("5700001", nums[0], nums[-1], []), completa_en_bloque=False)]
        elif modelo == "claude-haiku-5-5":
            pubs = [dict(pub("", nums[0], nums[-1], []), completa_en_bloque=False, relevancia="ninguna", titulo=f"Tabla {k}")
                    for k in range(trozos_barato)]
        return {"ultima_linea": la.ultima_linea_real(cuerpo), "publicaciones": pubs}, USO
    return f


def test_tabla_que_nadie_anota_no_deja_parcial_ni_se_relee_y_hereda_el_codigo(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[PAGS[0], CIFRAS, CIFRAS])
    vistos = []
    monkeypatch.setattr(la, "llamar", lector_que_no_anota_tablas(vistos))
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    # El modelo barato devolvió vacío: no hay relectura con el lector ni repetición.
    assert vistos == [("claude-sonnet-5-5", 1, 1), ("claude-haiku-5-5", 2, 2), ("claude-haiku-5-5", 3, 3)]
    assert est["estado"] == "INTEGRO" and est["bloques_con_problema"] == [] and est["tablas_releidas_con_el_lector"] == 0
    assert est["codigos_heredados"] == 2          # las dos continuaciones toman el código de la publicación abierta
    nota = json.loads((dest / "notas" / "05012026-MAT_p0003-0003.json").read_text())
    assert nota["estado"] == "INTEGRO" and nota["publicaciones"][0]["codigo"] == ""   # el archivo no lleva el código heredado
    assert nota["publicaciones"][0]["titulo"].startswith("Continuación")
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert "Estado: INTEGRO" in pre and "Continuación de tabla" not in pre   # el trozo se une a su publicación
    # Sin modelo de tablas, el lector tampoco deja el bloque en SIN_PUBLICACIONES.
    vistos.clear()
    dest2 = montar(tmp_path / "otra", paginas=[PAGS[0], CIFRAS])
    est2 = la.correr(dest2, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est2["estado"] == "INTEGRO" and len(vistos) == 2


def test_tabla_con_mas_de_dos_trozos_se_sigue_releyendo_con_el_lector(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[CIFRAS])
    vistos = []
    monkeypatch.setattr(la, "llamar", lector_que_no_anota_tablas(vistos, trozos_barato=3))
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    assert vistos == [("claude-haiku-5-5", 1, 1), ("claude-sonnet-5-5", 1, 1)] and est["tablas_releidas_con_el_lector"] == 1
    assert est["estado"] == "INTEGRO"   # el lector tampoco anotó nada y el control puso la continuación


def nota_vieja_sin_publicaciones(doc, blq, ultima):
    """Como la dejaba el lector antes del 22/12/2026: sin publicaciones y en SIN_PUBLICACIONES."""
    return {"doc": blq["doc"], "ini": blq["ini"], "fin": blq["fin"], "sha256_texto": blq["sha256"],
            "ultima_linea_real": la.ultima_linea_real(blq["texto"]), "ultima_linea_leida": ultima, "avisos": [],
            "publicaciones": [], "ultima_linea_ok": la.coincide_final(ultima, blq["texto"]),
            "paginas_sin_nota": list(range(blq["ini"], blq["fin"] + 1)), "estado": "SIN_PUBLICACIONES",
            "uso": {"entrada": 3000, "salida": 90, "costo_usd": 0.01, "intentos": 3, "via": "lote y directo"}}


def solo_sintesis(llamadas):
    def f(modelo, sistema, usuario, esquema, max_tokens):
        llamadas.append((modelo, esquema is None))
        if esquema is None:
            return "## Candidatas a la tabla del reporte", USO
        cuerpo = usuario.split("Bloque:\n", 1)[1]
        return {"ultima_linea": la.ultima_linea_real(cuerpo), "publicaciones": []}, USO
    return f


def test_nota_en_disco_de_tabla_sin_publicaciones_se_revalida_sin_llamar(tmp_path, monkeypatch):
    dest, doc, blq = bloque_de_tabla(tmp_path)
    (dest / "notas").mkdir()
    ruta = dest / "notas" / "05012026-MAT_p0001-0005.json"
    ruta.write_text(json.dumps(nota_vieja_sin_publicaciones(doc, blq, la.ultima_linea_real(blq["texto"]))))
    llamadas = []
    monkeypatch.setattr(la, "llamar", solo_sintesis(llamadas))
    est = la.correr(dest, False, 8, 5, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques_reutilizados"] == 1 and est["costo_lectura_usd"] == 0
    assert [sin_esquema for _, sin_esquema in llamadas] in ([], [True])   # ninguna lectura; a lo más, la síntesis
    nota = json.loads(ruta.read_text())
    assert nota["estado"] == "INTEGRO" and nota["paginas_sin_nota"] == [] and nota["uso"]["intentos"] == 3
    assert nota["publicaciones"][0]["titulo"].startswith("Continuación")
    assert any("sin nueva llamada" in a for a in nota["avisos"])


def test_nota_en_disco_sin_publicaciones_que_no_cumple_se_vuelve_a_leer(tmp_path, monkeypatch):
    # a) tabla pura cuya última línea guardada no coincide; b) bloque que no es tabla pura.
    for k, (paginas, ultima) in enumerate((([CIFRAS] * 5, "999 998 997 1.00 2.00 3.00 4.00 5.00 6.00"),
                                           ([CIFRAS] * 4 + [PAGS[0] * 5], None))):
        dest, doc, blq = bloque_de_tabla(tmp_path / str(k), paginas)
        (dest / "notas").mkdir()
        ruta = dest / "notas" / "05012026-MAT_p0001-0005.json"
        ruta.write_text(json.dumps(nota_vieja_sin_publicaciones(doc, blq, ultima or la.ultima_linea_real(blq["texto"]))))
        llamadas = []
        monkeypatch.setattr(la, "llamar", solo_sintesis(llamadas))
        est = la.correr(dest, False, 8, 5, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
        assert est["bloques_reutilizados"] == 0 and any(not sin_esquema for _, sin_esquema in llamadas)
        # La tabla releída sale íntegra (ahora sí con su última línea); lo que no es tabla sigue sin publicaciones.
        assert est["estado"] == ("INTEGRO" if k == 0 else "PARCIAL")
        if k == 1:
            assert "SIN_PUBLICACIONES" in est["bloques_con_problema"][0]


def test_la_continuacion_del_control_hereda_el_codigo_de_la_publicacion_abierta(tmp_path):
    _, doc, blq = bloque_de_tabla(tmp_path, [CIFRAS] * 10)
    b1, b2 = la.bloques_de(doc, 5)[0]
    abierta = dict(pub("5700002", 1, 5, []), completa_en_bloque=False, relevancia="baja")
    n1 = la.comprobar(doc, b1, {"ultima_linea": la.ultima_linea_real(b1["texto"]), "publicaciones": [abierta]})
    n2 = la.comprobar(doc, b2, {"ultima_linea": la.ultima_linea_real(b2["texto"]), "publicaciones": []})
    notas, heredados = la.heredar_codigos([n1, n2])
    assert heredados == 1 and notas[1]["publicaciones"][0]["codigo"] == "5700002" and notas[1]["publicaciones"][0]["codigo_heredado"]
    assert n2["publicaciones"][0]["codigo"] == ""          # la nota original no cambia
    grupos = la.agrupar(notas)
    assert len(grupos) == 1 and (grupos[0]["ini"], grupos[0]["fin"], grupos[0]["trozos"]) == (1, 10, 2)
    assert grupos[0]["titulo"] == "ACUERDO de prueba" and grupos[0]["relevancia"] == "baja"
    # Si la publicación anterior cerró en su bloque, no hay código que heredar.
    n1c = la.comprobar(doc, b1, {"ultima_linea": la.ultima_linea_real(b1["texto"]), "publicaciones": [pub("5700002", 1, 5, [])]})
    notas, heredados = la.heredar_codigos([n1c, n2])
    assert heredados == 0 and notas[1]["publicaciones"][0]["codigo"] == ""


# --- Bloque de lista de claves que el lector no anota (caso del 28/12/2026) ---

def pagina_de_claves(n, cuantas=51, clave="9XXPR0BA{n:02d}TX{k:05d}"):
    """Una página como las del DOF: su encabezado y una clave inventada con forma de NIV (17 caracteres) por línea."""
    cabeza = (f"{n}    DIARIO OFICIAL     Lunes 5 de enero de 2026" if n % 2 == 0
              else f"Lunes 5 de enero de 2026    DIARIO OFICIAL     {n}")
    return cabeza + "\n\n" + "\n".join(" " * 32 + clave.format(n=n, k=k) for k in range(cuantas))


LISTA = [pagina_de_claves(n) for n in range(1, 6)]


def sin_notas(doc, blq, ultima=None):
    return la.comprobar(doc, blq, {"ultima_linea": la.ultima_linea_real(blq["texto"]) if ultima is None else ultima,
                                   "publicaciones": []})


def test_lista_de_claves_que_el_lector_no_anota_la_anota_el_control(tmp_path):
    # Continuación sin título de una lista de claves alfanuméricas: el lector leyó hasta el final y no anotó nada.
    _, doc, blq = bloque_de_tabla(tmp_path, LISTA)
    assert (blq["ini"], blq["fin"]) == (1, 5)
    assert not la.es_tabla_numerica(doc, blq) and la.es_lista_de_claves(doc, blq)   # no llega al 90 % de dígitos
    nota = sin_notas(doc, blq)
    assert nota["estado"] == "INTEGRO" and nota["ultima_linea_ok"] and nota["paginas_sin_nota"] == []
    assert len(nota["publicaciones"]) == 1
    p = nota["publicaciones"][0]
    assert p["titulo"].startswith("Continuación de lista de claves") and p["codigo"] == "" and p["completa_en_bloque"] is False
    assert (p["pagina_inicio"], p["pagina_fin"]) == (1, 5) and p["relevancia"] == "ninguna" and p["tipo"] == "otro"
    assert p["citas"] == [] and p["citas_no_localizadas"] == 0 and p["vigencia"] == "no consta" and p["materias"] == []
    assert set(la.E_LECTOR["properties"]["publicaciones"]["items"]["required"]) <= set(p)
    assert any("control" in a and "lista de claves" in a for a in nota["avisos"])
    assert "Avisos del control" in la.nota_md(doc, nota)
    # Claves de solo dígitos, una por línea, también son lista.
    _, doc, blq = bloque_de_tabla(tmp_path / "digitos", [pagina_de_claves(n, clave="{n:02d}{k:010d}") for n in range(1, 6)])
    assert la.es_lista_de_claves(doc, blq) and sin_notas(doc, blq)["estado"] == "INTEGRO"


def test_sin_publicaciones_sigue_valiendo_para_lo_que_no_es_lista_pura(tmp_path):
    palabras = pagina_de_claves(5, clave="PALABRASENLISTADAS")                     # lista de palabras, sin dígitos
    casos = {"prosa": LISTA[:4] + [PAGS[0] * 5],                                   # una página de prosa normativa
             "normativa": LISTA[:4] + [LISTA[4] + "\nTRANSITORIOS"],               # una palabra normativa
             "palabras": LISTA[:4] + [palabras],
             "todo_palabras": [pagina_de_claves(n, clave="PALABRASENLISTADAS") for n in range(1, 6)],
             "pocas": LISTA[:4] + [pagina_de_claves(5, cuantas=19)],               # una página casi vacía
             "varias_por_linea": LISTA[:4] + [pagina_de_claves(5, clave="9XXPR0BA05TX{k:05d} 9XXPR0BA05TY{k:05d}")],
             "minusculas": LISTA[:4] + [pagina_de_claves(5, clave="clave{k:05d}deprueba")],
             "cortas": LISTA[:4] + [pagina_de_claves(5, clave="A{k:05d}")],
             "renglones": LISTA[:4] + [LISTA[4] + "\nSe da a conocer\nla relación\nde unidades"]}   # menos del 95 %
    for k, paginas in casos.items():
        _, doc, blq = bloque_de_tabla(tmp_path / k, paginas)
        assert not la.es_lista_de_claves(doc, blq) and not la.es_tabla_numerica(doc, blq), k
        nota = sin_notas(doc, blq)
        assert nota["estado"] == "SIN_PUBLICACIONES" and nota["publicaciones"] == [] and nota["avisos"] == [], k
        assert nota["paginas_sin_nota"] == [1, 2, 3, 4, 5], k
    # Un título del índice oficial dentro del bloque (aunque no traiga palabras normativas) también lo descarta.
    _, doc, _ = bloque_de_tabla(tmp_path / "indice", LISTA)
    titulo = "TIPO de cambio para solventar obligaciones denominadas en moneda extranjera"
    con_indice = dict(doc, indice=[{"codigo": "5700009", "organismo": "BANCO DE PRUEBA", "titulo": titulo, "url": ""}])
    blq = la._bloque(doc["id"], 1, LISTA[:4] + [LISTA[4] + "\n" + titulo])
    assert la.es_lista_de_claves(doc, blq) and not la.es_lista_de_claves(con_indice, blq)
    nota = sin_notas(con_indice, blq)
    assert nota["estado"] == "SIN_PUBLICACIONES" and nota["publicaciones"] == []


def test_lista_de_claves_sin_notas_y_con_ultima_linea_falsa_no_se_anota(tmp_path):
    _, doc, blq = bloque_de_tabla(tmp_path, LISTA)
    for dicha in ("9XXPR0BA99TX99999", ""):
        nota = sin_notas(doc, blq, dicha)
        assert nota["estado"] == "ULTIMA_LINEA_NO_COINCIDE" and nota["publicaciones"] == []
        assert nota["paginas_sin_nota"] == [1, 2, 3, 4, 5]


def test_lista_de_claves_la_lee_el_lector_no_deja_parcial_y_hereda_el_codigo(tmp_path, monkeypatch):
    dest = montar(tmp_path, paginas=[PAGS[0], LISTA[1], LISTA[2]])
    vistos = []
    monkeypatch.setattr(la, "llamar", lector_que_no_anota_tablas(vistos))
    est = la.correr(dest, False, 8, 1, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    # La lista no cambia de modelo: no es «tabla numérica» para el plan y la lee el lector, una vez.
    assert vistos == [("claude-sonnet-5-5", 1, 1), ("claude-sonnet-5-5", 2, 2), ("claude-sonnet-5-5", 3, 3)]
    assert est["bloques_tabla_numerica"] == 0 and est["tablas_releidas_con_el_lector"] == 0
    assert est["estado"] == "INTEGRO" and est["bloques_con_problema"] == [] and est["codigos_heredados"] == 2
    nota = json.loads((dest / "notas" / "05012026-MAT_p0003-0003.json").read_text())
    assert nota["estado"] == "INTEGRO" and nota["publicaciones"][0]["codigo"] == ""
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert "Estado: INTEGRO" in pre and "Continuación de lista" not in pre   # el trozo se une a su publicación


def test_nota_en_disco_de_lista_sin_publicaciones_se_revalida_sin_llamar(tmp_path, monkeypatch):
    dest, doc, blq = bloque_de_tabla(tmp_path, LISTA)
    (dest / "notas").mkdir()
    ruta = dest / "notas" / "05012026-MAT_p0001-0005.json"
    ruta.write_text(json.dumps(nota_vieja_sin_publicaciones(doc, blq, la.ultima_linea_real(blq["texto"]))))
    llamadas = []
    monkeypatch.setattr(la, "llamar", solo_sintesis(llamadas))
    est = la.correr(dest, False, 8, 5, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques_reutilizados"] == 1 and est["costo_lectura_usd"] == 0
    assert [sin_esquema for _, sin_esquema in llamadas] in ([], [True])   # ninguna lectura; a lo más, la síntesis
    nota = json.loads(ruta.read_text())
    assert nota["estado"] == "INTEGRO" and nota["paginas_sin_nota"] == [] and nota["uso"]["intentos"] == 3
    assert nota["publicaciones"][0]["titulo"].startswith("Continuación de lista de claves")
    assert any("sin nueva llamada" in a for a in nota["avisos"])
    # Con la última línea guardada falsa no se revalida: se vuelve a leer.
    dest, doc, blq = bloque_de_tabla(tmp_path / "falsa", LISTA)
    (dest / "notas").mkdir()
    (dest / "notas" / "05012026-MAT_p0001-0005.json").write_text(json.dumps(nota_vieja_sin_publicaciones(doc, blq, "9XXPR0BA99TX99999")))
    llamadas.clear()
    est = la.correr(dest, False, 8, 5, 1, "claude-sonnet-5-5", "claude-opus-5-5", m_tablas="claude-haiku-5-5")
    assert est["bloques_reutilizados"] == 0 and any(not sin_esquema for _, sin_esquema in llamadas)


# --- Publicaciones «fantasma» que el lector toma del índice de la edición (caso del 30/12/2026) ---

T_UNO = "Acuerdo de prueba por el que se da a conocer el anexo ficticio de las reglas inventadas para el ejercicio de prueba."
T_DOS = "Acuerdo de prueba por el que se modifican las reglas inventadas del programa ficticio de apoyo a la lectura."
T_TRES = "Aviso de prueba por el que se da a conocer el calendario inventado del fondo ficticio de fomento a la educación artística."
INDICE_F = [{"codigo": c, "titulo": t, "organismo": o, "url": f"https://dof.gob.mx/nota_detalle.php?codigo={c}&fecha=05/01/2026"}
            for c, t, o in (("5700011", T_UNO, "SECRETARIA DE PRUEBA"), ("5700012", T_DOS, "INSTITUTO DE PRUEBA"),
                            ("5700013", T_TRES, "INSTITUTO DE PRUEBA"))]


def entrada_de_indice(titulo, pagina, guia="." * 70):
    """Como en la página de contenido del DOF: el título en dos renglones, la guía de puntos y la página donde empieza."""
    corte = titulo.index(" ", len(titulo) // 2)
    return f"     {titulo[:corte]}\n     {titulo[corte + 1:]} {guia} {pagina}"


def titulo_en_el_cuerpo(titulo):
    """Como en el cuerpo del DOF: la primera palabra en mayúsculas y el título partido en dos renglones."""
    primera, resto = titulo.split(" ", 1)
    corte = resto.index(" ", len(resto) // 2)
    return f"{primera.upper()} {resto[:corte]}\n{resto[corte + 1:]}"


def pagina_f(n, *lineas):
    return "\n".join([f"{n}     DIARIO OFICIAL     Lunes 5 de enero de 2026", *lineas,
                      f"Regla inventada {n}: el trámite ficticio se presenta en {n} días.", f"Última línea de la página {n}."])


CONTENIDO_F = ("No. de publicación: 3/2026          Ciudad de México, lunes 5 de enero de 2026\n\n"
               "                    CONTENIDO\n                    PODER EJECUTIVO\n\n     SECRETARIA DE PRUEBA\n\n"
               + entrada_de_indice(T_UNO, 2) + "\n\n     INSTITUTO DE PRUEBA\n\n" + entrada_de_indice(T_DOS, 7) + "\n\n"
               + entrada_de_indice(T_TRES, 9))
# Nueve páginas: 1, contenido; 2 a 6, la primera publicación; 7 y 8, la segunda; 9, la tercera (en mayúsculas y sin acentos).
PAGS_F = ([CONTENIDO_F, pagina_f(2, "SECRETARIA DE PRUEBA", titulo_en_el_cuerpo(T_UNO))] + [pagina_f(n) for n in (3, 4, 5, 6)]
          + [pagina_f(7, "INSTITUTO DE PRUEBA", titulo_en_el_cuerpo(T_DOS)), pagina_f(8),
             pagina_f(9, "AVISO DE PRUEBA POR EL QUE SE DA A CONOCER EL CALENDARIO INVENTADO DEL FONDO",
                      "FICTICIO DE FOMENTO A LA EDUCACION ARTISTICA.")])


def edicion_f(tmp_path, paginas=None, por_bloque=3, ocr=None, indice=None):
    dest = montar(tmp_path, paginas=paginas or PAGS_F, ocr=ocr, paginas_ocr=tuple(ocr or ()))
    ruta = dest / "dof" / "inventario.json"
    inv = json.loads(ruta.read_text())
    inv["ediciones"][0]["notas"] = indice or INDICE_F
    ruta.write_text(json.dumps(inv))
    doc = la.universo(dest)[0][0]
    return dest, doc, la.bloques_de(doc, por_bloque)[0]


def fantasma(codigo, titulo, ini, fin, resumen="El índice la lista, pero su texto no aparece en las páginas de este bloque.", **cambios):
    """Como las del 30/12/2026: la entrada del índice anotada en un bloque que no trae esa publicación."""
    return {"codigo": codigo, "titulo": titulo, "organismo": "Instituto de Prueba", "pagina_inicio": ini, "pagina_fin": fin,
            "completa_en_bloque": False, "tipo": "acuerdo", "resumen": resumen, "sujetos_obligados": "no consta",
            "plazos": "no consta", "vigencia": "no consta", "transitorios": "no consta", "efectos": "no consta",
            "materias": ["social"], "relevancia": "media", "citas": [], **cambios}


def leida(codigo, titulo, ini, fin):
    """Una publicación que sí está en esas páginas, con su cita literal."""
    return dict(pub(codigo, ini, fin, [f"Regla inventada {ini}: el trámite ficticio se presenta en {ini} días."]),
                titulo=titulo, completa_en_bloque=False)


def comprobada(doc, blq, pubs):
    return la.comprobar(doc, blq, {"ultima_linea": la.ultima_linea_real(blq["texto"]), "publicaciones": pubs})


def test_paginas_de_contenido_solo_al_principio_de_una_edicion(tmp_path):
    indice2 = "2     DIARIO OFICIAL     Lunes 5 de enero de 2026\n\n" + entrada_de_indice(T_DOS, 7) + "\n\n" + entrada_de_indice(T_TRES, 9)
    _, doc, _ = edicion_f(tmp_path)
    b = la._bloque(doc["id"], 1, [CONTENIDO_F, indice2, PAGS_F[2], "INDICE\n" + PAGS_F[3], indice2])
    assert la.paginas_de_contenido(doc, b) == {1, 2}          # seguidas desde la página 1; la 4 y la 5 ya son texto
    assert la.paginas_de_contenido(doc, la._bloque(doc["id"], 4, [indice2, CONTENIDO_F])) == set()   # no empieza en la 1
    assert la.paginas_de_contenido(dict(doc, tipo="anexo"), b) == set()                               # un anexo no trae el contenido
    # Un solo renglón con guía y sin cabecera no basta; con la cabecera «INDICE», sí.
    un_renglon = "Portada de prueba\n" + entrada_de_indice(T_DOS, 7)
    assert la.paginas_de_contenido(doc, la._bloque(doc["id"], 1, [un_renglon, PAGS_F[2]])) == set()
    assert la.paginas_de_contenido(doc, la._bloque(doc["id"], 1, ["          INDICE\n" + un_renglon, PAGS_F[2]])) == {1}


def test_publicacion_fantasma_tomada_del_indice_se_quita(tmp_path):
    # La página 1 trae además su OCR, con la guía de puntos mal reconocida (como la portada real).
    ocr = {1: "CONTENIDO\n\n" + entrada_de_indice(T_DOS, 7, "...oooncicicnnnn cnn nono anar") + "\n" + entrada_de_indice(T_TRES, 9, "ooncic nina")}
    _, doc, (b1, b2, b3) = edicion_f(tmp_path, ocr=ocr)
    assert [(b["ini"], b["fin"]) for b in (b1, b2, b3)] == [(1, 3), (4, 6), (7, 9)] and "[OCR de la página 1" in b1["texto"]
    # Bloque de pura continuación: los dos títulos solo están en el índice que viaja en la instrucción.
    nota = comprobada(doc, b2, [leida("5700011", T_UNO, 4, 6), fantasma("5700012", T_DOS, 4, 6),
                                fantasma("5700013", T_TRES, 4, 4, resumen="Figura en el índice; el texto queda fuera del bloque.")])
    assert [p["codigo"] for p in nota["publicaciones"]] == ["5700011"]
    assert nota["estado"] == "INTEGRO" and nota["paginas_sin_nota"] == []
    quitadas = [a for a in nota["avisos"] if "control" in a and "quitó" in a]
    assert len(quitadas) == 2 and "5700012" in quitadas[0] and "5700013" in quitadas[1]
    assert "Avisos del control" in la.nota_md(doc, nota) and T_DOS not in la.nota_md(doc, nota)
    # Bloque con la página de contenido: los títulos están ahí (texto y OCR), pero las publicaciones empiezan después.
    assert la.paginas_de_contenido(doc, b1) == {1}
    nota = comprobada(doc, b1, [leida("5700011", T_UNO, 2, 3), fantasma("5700012", T_DOS, 1, 1), fantasma("5700013", T_TRES, 1, 1)])
    assert [p["codigo"] for p in nota["publicaciones"]] == ["5700011"] and nota["estado"] == "INTEGRO"
    assert nota["paginas_sin_nota"] == [1]                    # la página de contenido queda sin publicación, como es
    assert sum("quitó" in a for a in nota["avisos"]) == 2
    # Sin las fantasmas, el inventario da el rango real de cada publicación.
    n3 = comprobada(doc, b3, [leida("5700012", T_DOS, 7, 8), leida("5700013", T_TRES, 9, 9)])
    grupos = {g["codigo"]: (g["ini"], g["fin"]) for g in la.agrupar([comprobada(doc, b1, [leida("5700011", T_UNO, 2, 3),
              fantasma("5700012", T_DOS, 1, 1)]), nota, n3])}
    assert grupos["5700012"] == (7, 8) and grupos["5700013"] == (9, 9)


def test_lo_que_no_es_fantasma_no_se_quita(tmp_path):
    _, doc, (b1, b2, b3) = edicion_f(tmp_path)
    buena = leida("5700011", T_UNO, 4, 6)

    def queda(blq, pubs, d=None):
        nota = comprobada(d or doc, blq, pubs)
        return len(nota["publicaciones"]) == len(pubs) and not any("quitó la nota" in a for a in nota["avisos"])

    # Nota mínima legítima (aviso sin citas ni datos) cuyo título sí está en el bloque, en mayúsculas y sin acentos.
    assert queda(b3, [leida("5700012", T_DOS, 7, 8), fantasma("5700013", T_TRES, 9, 9, tipo="aviso", relevancia="baja", completa_en_bloque=True)])
    # Una sola publicación en el bloque, o todas con la misma forma: no se quita nada.
    assert queda(b2, [fantasma("5700012", T_DOS, 4, 6)])
    assert queda(b2, [fantasma("5700012", T_DOS, 4, 6), fantasma("5700013", T_TRES, 4, 6)])
    # Con alguna cita (localizada o no), con algún dato, sin código o con un código que no es del índice.
    assert queda(b2, [buena, fantasma("5700012", T_DOS, 4, 6, citas=["Regla inventada 5: el trámite ficticio se presenta en 5 días."])])
    assert queda(b2, [buena, fantasma("5700012", T_DOS, 4, 6, citas=["Esta frase inventada no está en el bloque."])])
    assert queda(b2, [buena, fantasma("5700012", T_DOS, 4, 6, vigencia="al día siguiente de su publicación")])
    assert queda(b2, [buena, fantasma("", T_DOS, 4, 6)])
    assert queda(b2, [buena, fantasma("5799999", T_DOS, 4, 6)])
    # El título que dio el lector sí está en el bloque, aunque el del índice no (en el cuerpo se llama distinto).
    assert queda(b2, [buena, fantasma("5700012", "Regla inventada 5: el trámite ficticio se presenta en 5 días.", 5, 5)])
    # Un título del índice demasiado corto para compararlo no prueba nada.
    corto = dict(doc, indice=doc["indice"] + [{"codigo": "5700014", "organismo": "AVISOS", "titulo": "Judiciales.", "url": ""}])
    assert queda(b2, [buena, fantasma("5700014", "Judiciales.", 4, 6)], corto)
    # Un título que empieza igual que otro que sí está en el bloque no se puede distinguir: se queda.
    gemelo = T_DOS.replace("apoyo a la lectura", "apoyo a la escritura")
    assert la.plano(gemelo)[:la.FANTASMA_PREFIJO] == la.plano(T_DOS)[:la.FANTASMA_PREFIJO] and gemelo != T_DOS
    con_gemelo = dict(doc, indice=doc["indice"] + [{"codigo": "5700015", "organismo": "INSTITUTO DE PRUEBA", "titulo": gemelo, "url": ""}])
    assert queda(b3, [leida("5700012", T_DOS, 7, 8), leida("5700013", T_TRES, 9, 9), fantasma("5700015", gemelo, 7, 9)], con_gemelo)
    assert not queda(b2, [buena, fantasma("5700015", gemelo, 4, 6)], con_gemelo)   # donde no está ninguno de los dos, sí se quita
    # Una página con «INDICE» a media edición no es el contenido: el título que está en ella cuenta.
    con_indice_propio = la._bloque(doc["id"], 7, [PAGS_F[6], PAGS_F[7], "INDICE\n" + PAGS_F[8]])
    assert queda(con_indice_propio, [leida("5700012", T_DOS, 7, 8), fantasma("5700013", T_TRES, 9, 9)])
    # En un anexo no hay página de contenido de la edición: un título en su primera página cuenta.
    anexo = la._bloque(doc["id"], 1, ["CONTENIDO\n" + titulo_en_el_cuerpo(T_DOS) + "\nÚltima línea de la página 1.", PAGS_F[2]])
    assert queda(anexo, [leida("5700011", T_UNO, 2, 2), fantasma("5700012", T_DOS, 1, 1)], dict(doc, tipo="anexo"))
    assert not queda(anexo, [leida("5700011", T_UNO, 2, 2), fantasma("5700012", T_DOS, 1, 1)])   # en la edición sí es el contenido


def nota_vieja_con_fantasmas(doc, blq, reales, fantasmas):
    """Como la dejaba el lector antes del 31/12/2026: íntegra, con las entradas del índice entre sus publicaciones."""
    nota = comprobada(doc, blq, reales)
    nota["publicaciones"] += [dict(f, citas_no_localizadas=0) for f in fantasmas]
    cubiertas = {x for p in nota["publicaciones"] for x in range(p["pagina_inicio"], p["pagina_fin"] + 1)}
    nota["paginas_sin_nota"] = [x for x in range(blq["ini"], blq["fin"] + 1) if x not in cubiertas]
    nota["uso"] = {"entrada": 9000, "salida": 700, "costo_usd": 0.02, "intentos": 1, "via": "lote", "modelo": "claude-sonnet-5-5"}
    return nota


def test_nota_en_disco_con_fantasmas_se_depura_sin_llamar(tmp_path, monkeypatch):
    dest, doc, (b1, b2, b3) = edicion_f(tmp_path)
    (dest / "notas").mkdir()
    viejas = [nota_vieja_con_fantasmas(doc, b1, [leida("5700011", T_UNO, 2, 3)], [fantasma("5700012", T_DOS, 1, 1), fantasma("5700013", T_TRES, 1, 1)]),
              nota_vieja_con_fantasmas(doc, b2, [leida("5700011", T_UNO, 4, 6)], [fantasma("5700012", T_DOS, 4, 6), fantasma("5700013", T_TRES, 4, 6)]),
              nota_vieja_con_fantasmas(doc, b3, [leida("5700012", T_DOS, 7, 8), leida("5700013", T_TRES, 9, 9)], [])]
    assert [len(n["publicaciones"]) for n in viejas] == [3, 3, 2] and all(n["estado"] == "INTEGRO" for n in viejas)
    rutas = [dest / "notas" / f"05012026-MAT_p{n['ini']:04d}-{n['fin']:04d}.json" for n in viejas]
    for ruta, n in zip(rutas, viejas):
        ruta.write_text(json.dumps(n))
    llamadas = []
    monkeypatch.setattr(la, "llamar", solo_sintesis(llamadas))
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques_reutilizados"] == 3 and est["costo_lectura_usd"] == 0
    assert [sin_esquema for _, sin_esquema in llamadas] in ([], [True])   # ninguna lectura; a lo más, la síntesis
    assert est["publicaciones_anotadas"] == 4 and est["titulos_del_indice_sin_nota"] == 0
    for ruta in rutas[:2]:
        nota = json.loads(ruta.read_text())
        assert [p["codigo"] for p in nota["publicaciones"]] == ["5700011"] and nota["estado"] == "INTEGRO"
        assert nota["uso"]["intentos"] == 1 and sum("quitó" in a for a in nota["avisos"]) == 2
        assert any("sin nueva llamada" in a for a in nota["avisos"])
        assert T_DOS not in ruta.with_suffix(".md").read_text()
    assert json.loads(rutas[0].read_text())["paginas_sin_nota"] == [1]
    assert json.loads(rutas[2].read_text()) == viejas[2]                  # la nota sin fantasmas no se toca
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert f"- 5700012 · SECRETARIA DE PRUEBA · {T_DOS} · p. 7-8 · media" in pre
    assert f"- 5700013 · SECRETARIA DE PRUEBA · {T_TRES} · p. 9-9 · media" in pre
    # Una segunda corrida ya no encuentra nada que quitar: las notas quedan iguales.
    antes = [ruta.read_text() for ruta in rutas]
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "INTEGRO" and est["bloques_reutilizados"] == 3 and [ruta.read_text() for ruta in rutas] == antes


def test_un_fantasma_ya_no_tapa_un_titulo_del_indice_sin_nota(tmp_path, monkeypatch):
    # El lector anota la tercera publicación solo como fantasma (en el bloque de continuación) y la omite donde sí está.
    dest, doc, _ = edicion_f(tmp_path)

    def lector(modelo, sistema, usuario, esquema, max_tokens):
        if esquema is None:
            return "## Candidatas a la tabla del reporte\n\n### 5700011 · algo.", USO
        cuerpo = usuario.split("Bloque:\n", 1)[1]
        ini = int(__import__("re").findall(r"<<<PÁGINA (\d+)>>>", cuerpo)[0])
        pubs = {1: [leida("5700011", T_UNO, 2, 3)],
                4: [leida("5700011", T_UNO, 4, 6), fantasma("5700013", T_TRES, 4, 6)],
                7: [leida("5700012", T_DOS, 7, 9)]}[ini]
        return {"ultima_linea": la.ultima_linea_real(cuerpo), "publicaciones": pubs}, USO
    monkeypatch.setattr(la, "llamar", lector)
    est = la.correr(dest, False, 8, 3, 1, "claude-sonnet-5-5", "claude-opus-5-5")
    assert est["estado"] == "INTEGRO" and est["publicaciones_anotadas"] == 3
    assert est["titulos_del_indice_sin_nota"] == 1            # antes la fantasma lo daba por anotado
    pre = (dest / "notas" / "PRELIMINAR_API.md").read_text()
    assert "Título del índice sin nota: 2026-01-05 MAT · 5700013" in pre and "- 5700013 ·" not in pre
