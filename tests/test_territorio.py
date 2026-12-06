"""Conector de mapas con un transporte falso: sin red. La prueba en vivo se corre aparte:
    TERRITORIO_EN_VIVO=1 python -m pytest tests/test_territorio.py
"""
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from proyecto import territorio as t
from proyecto.ficha import FUENTE_ARQUITECTO, Ficha

PRC_NORTE = {"layers": [{"id": 20, "name": "PRC_Providencia_ZCH"}, {"id": 21, "name": "PRC_Providencia"},
                        {"id": 31, "name": "PRC_Santiago"}, {"id": 17, "name": "PRC_Ñuñoa"}]}
PRC_SUR = {"layers": [{"id": 10, "name": "PRC_Maipú"}]}


class Falso:
    """Responde según la URL; `capas` mapea capa → features."""

    def __init__(self, capas=None, puntaje=95.0, candidatos=None):
        self.capas = capas or {}
        self.candidatos = [{"address": "1131 COMPAÑIA DE JESUS", "score": puntaje,
                            "location": {"x": -70.6524, "y": -33.4385}}] if candidatos is None else candidatos
        self.llamadas = []

    def __call__(self, url, params):
        self.llamadas.append((url, params))
        if url == t.GEOCODER:
            return {"candidates": self.candidatos}
        if url == t.PRC_SERVICIOS[0]:
            return PRC_NORTE
        if url == t.PRC_SERVICIOS[1]:
            return PRC_SUR
        capa = self.capas.get(url.removesuffix("/query"), [])
        if callable(capa):  # depende del punto consultado
            capa = capa(params["geometry"])
        return {"features": [{"attributes": a} for a in capa]}


SANTIAGO_PRC = f"{t.PRC_SERVICIOS[0]}/31"
ZONA_F = [{"ZONA": "F", "NOM": "Zona F", "UPERM": "Equipamiento", "P_DO": "27/01/1990", "T_DO": "Resolución", "N_DOC": "26"}]


class Basicos(unittest.TestCase):
    def test_radio(self):
        self.assertEqual(t.radio(None), t.RADIO_MINIMO)
        self.assertAlmostEqual(t.radio(10_000), 56.42 + t.MARGEN, places=1)

    def test_capa_prc_por_comuna(self):
        http = Falso()
        self.assertEqual(t.capa_prc("Providencia", http), f"{t.PRC_SERVICIOS[0]}/21")
        self.assertEqual(t.capa_prc("Ñuñoa", http), f"{t.PRC_SERVICIOS[0]}/17")
        self.assertEqual(t.capa_prc("maipu", http), f"{t.PRC_SERVICIOS[1]}/10")
        self.assertIsNone(t.capa_prc("Las Condes", http))


class Consulta(unittest.TestCase):
    def test_zona_tipica_y_cauce(self):
        http = Falso({SANTIAGO_PRC: ZONA_F,
                      t.ZONA_TIPICA: [{"NOMBRE": "Plaza de Armas", "CATEGORIA": "Zona Típica",
                                       "TIPO_DECRE": "Decreto Supremo", "NUM_DEC": 1551}],
                      t.CAUCES: [{"NOMBRE": "Rio Mapocho", "TIPO": "Rio"}]})
        r = t.consultar("Compañía de Jesús 1131", "Santiago", 1000, http)
        self.assertTrue(r.confiable)
        self.assertIs(r.capa("zona_tipica").valor, True)
        self.assertIn("1551", r.capa("zona_tipica").cita)
        self.assertIsNone(r.capa("intersecta_cauce").valor)  # cerca no es intersectar: decide el arquitecto
        self.assertTrue(any("no activa la aprobación de la DGA" in a for a in r.avisos))
        self.assertEqual(r.capa("prc").valor, "Zona F")

    def test_consulta_con_radio_y_punto_en_4326(self):
        http = Falso({SANTIAGO_PRC: ZONA_F})
        t.consultar("Compañía de Jesús 1131", "Santiago", 1000, http)
        params = dict(http.llamadas)[f"{t.CAUCES}/query"]
        self.assertEqual(params["inSR"], 4326)
        self.assertEqual(params["distance"], round(t.radio(1000)))
        self.assertEqual(params["geometry"], "-70.6524,-33.4385")

    def test_sin_nada_cerca(self):
        r = t.consultar("Compañía de Jesús 1131", "Santiago", None, Falso({SANTIAGO_PRC: ZONA_F}))
        self.assertIs(r.capa("zona_tipica").valor, False)
        self.assertIs(r.capa("intersecta_cauce").valor, False)
        self.assertEqual(r.avisos, [])

    def test_monumento_cerca_queda_sin_decidir(self):
        r = t.consultar("x", "Santiago", None, Falso({SANTIAGO_PRC: ZONA_F, t.MONUMENTOS: [{"NOMBRE": "Correo Central"}]}))
        self.assertIsNone(r.capa("zona_tipica").valor)
        self.assertTrue(any("Correo Central" in a for a in r.avisos))

    def test_riesgo_prms(self):
        r = t.consultar("x", "Santiago", None, Falso({SANTIAGO_PRC: ZONA_F, t.PRMS_RIESGO[0]: [
            {"NOMBRE": "Remoción en Masa", "NORMA": "Art. 8.2.1.4"}]}))
        self.assertEqual(r.capa("riesgo").valor, "Remoción en Masa")
        self.assertTrue(any("riesgo" in a for a in r.avisos))

    def test_punto_fuera_de_la_comuna_no_es_confiable(self):
        r = t.consultar("x", "Santiago", None, Falso())
        self.assertFalse(r.confiable)
        self.assertTrue(any("otra comuna" in a for a in r.avisos))

    def test_puntaje_bajo_no_es_confiable(self):
        self.assertFalse(t.consultar("x", "Santiago", None, Falso({SANTIAGO_PRC: ZONA_F}, puntaje=60)).confiable)

    def test_direccion_no_encontrada(self):
        r = t.consultar("x", "Santiago", None, Falso(candidatos=[]))
        self.assertIsNone(r.punto)
        self.assertEqual(r.resultados, [])

    def test_homonimo_elige_el_candidato_de_la_comuna(self):
        candidatos = [
            {"address": "3010 SIMON BOLIVAR", "score": 99, "location": {"x": -70.94, "y": -53.17}},  # Punta Arenas
            {"address": "3010 SIMON BOLIVAR", "score": 97, "location": {"x": -71.54, "y": -33.03}},  # Viña, fuera de la RM
            {"address": "3010 SIMON BOLIVAR", "score": 90, "location": {"x": -70.70, "y": -33.40}},  # en la RM, otra comuna
            {"address": "3010 SIMON BOLIVAR", "score": 88, "location": {"x": -70.598, "y": -33.449}},  # Ñuñoa
        ]
        nunoa = f"{t.PRC_SERVICIOS[0]}/17"
        http = Falso({nunoa: lambda g: [{"ZONA": "Z-1", "NOM": "Zona 1"}] if g == "-70.598,-33.449" else []},
                     candidatos=candidatos)
        r = t.consultar("Simón Bolívar 3010", "Ñuñoa", None, http)
        self.assertTrue(r.confiable, r.avisos)
        self.assertEqual((r.punto.lon, r.punto.lat), (-70.598, -33.449))
        self.assertEqual(r.capa("prc").valor, "Zona 1")

    def test_geocodifica_dentro_de_la_rm(self):
        http = Falso({SANTIAGO_PRC: ZONA_F})
        t.consultar("Monjitas 690", "Santiago", None, http)
        params = dict(http.llamadas)[t.GEOCODER]
        self.assertEqual(params["SingleLine"], "Monjitas 690")
        self.assertIn("-71.75", params["searchExtent"])
        self.assertEqual(dict(http.llamadas)[f"{SANTIAGO_PRC}/query"]["distance"], t.RADIO_ZONA)

    def test_comuna_sin_prc_avisa(self):
        r = t.consultar("x", "Las Condes", None, Falso())
        self.assertTrue(r.confiable)
        self.assertTrue(any("No hay capa PRC" in a for a in r.avisos))

    def test_error_del_servicio(self):
        def roto(url, params):
            raise t.TerritorioError("caído")
        with self.assertRaises(t.TerritorioError):
            t.consultar("x", "Santiago", None, roto)


class Ficha_(unittest.TestCase):
    def ficha(self):
        f = Ficha()
        f.registrar("direccion", "Compañía de Jesús 1131", "conversación")
        f.registrar("comuna", "Santiago", "conversación")
        return f

    def test_usar_registra_con_fuente_y_cita(self):
        f = self.ficha()
        r = t.desde_ficha(f, Falso({SANTIAGO_PRC: ZONA_F, t.ZONA_TIPICA: [{"NOMBRE": "Plaza de Armas"}]}))
        self.assertEqual(t.usar(f, r), ["zona_tipica", "intersecta_cauce"])
        self.assertIs(f.valor("zona_tipica"), True)
        self.assertIn("ZT_MN", f.datos["zona_tipica"].fuente)
        self.assertIn("Plaza de Armas", f.datos["zona_tipica"].cita)
        self.assertIs(f.valor("intersecta_cauce"), False)

    def test_arquitecto_manda(self):
        f = self.ficha()
        f.registrar("intersecta_cauce", "sí", FUENTE_ARQUITECTO)
        t.usar(f, t.desde_ficha(f, Falso({SANTIAGO_PRC: ZONA_F})))
        self.assertIs(f.valor("intersecta_cauce"), True)
        self.assertEqual(f.conflictos(), [])

    def test_otra_fuente_distinta_queda_en_conflicto(self):
        f = self.ficha()
        f.registrar("zona_tipica", "no", "memoria.pdf, p. 2")
        t.usar(f, t.desde_ficha(f, Falso({SANTIAGO_PRC: ZONA_F, t.ZONA_TIPICA: [{"NOMBRE": "Plaza de Armas"}]})))
        self.assertIn("zona_tipica", f.conflictos())

    def test_cauce_cerca_no_se_registra_en_la_ficha(self):
        f = self.ficha()
        r = t.desde_ficha(f, Falso({SANTIAGO_PRC: ZONA_F, t.CAUCES: [{"NOMBRE": "Rio Mapocho", "TIPO": "Rio"}]}))
        self.assertEqual(t.usar(f, r), ["zona_tipica"])
        self.assertIsNone(f.valor("intersecta_cauce"))  # sigue sin decidir: lo decide el arquitecto

    def test_no_confiable_no_registra(self):
        f = self.ficha()
        self.assertEqual(t.usar(f, t.desde_ficha(f, Falso())), [])
        self.assertIsNone(f.valor("zona_tipica"))

    def test_falta_direccion(self):
        with self.assertRaises(t.TerritorioError):
            t.desde_ficha(Ficha(), Falso())


@unittest.skipUnless(os.getenv("TERRITORIO_EN_VIVO"), "prueba en vivo contra las capas públicas")
class EnVivo(unittest.TestCase):
    def test_plaza_de_armas(self):
        r = t.consultar("Compañía de Jesús 1131", "Santiago", 1500)
        self.assertTrue(r.confiable, r.avisos)
        self.assertIs(r.capa("zona_tipica").valor, True)


if __name__ == "__main__":
    unittest.main()
