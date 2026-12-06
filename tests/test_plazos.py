"""Motor de plazos de la Ley 21.826 (DDU 555). Sin red ni claves."""
from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from proyecto import plazos
from proyecto.plazos import calcular, es_habil, habiles_entre, plazo_revision, sumar_habiles

D = date


class Habiles(unittest.TestCase):
    def test_feriados_cargados(self):
        self.assertIn(D(2026, 9, 18), plazos.FERIADOS)
        self.assertIn(D(2027, 1, 1), plazos.FERIADOS)

    def test_fin_de_semana_y_feriado_no_son_habiles(self):
        self.assertFalse(es_habil(D(2026, 7, 4)))   # sábado
        self.assertFalse(es_habil(D(2026, 7, 16)))  # Virgen del Carmen (jueves)
        self.assertTrue(es_habil(D(2026, 7, 17)))

    def test_cuenta_desde_el_dia_siguiente(self):
        self.assertEqual(sumar_habiles(D(2026, 7, 1), 1), D(2026, 7, 2))
        self.assertEqual(sumar_habiles(D(2026, 7, 3), 1), D(2026, 7, 6))  # viernes → lunes

    def test_salta_fiestas_patrias(self):
        # jue 17-09 → vie 18 y sáb 19 feriados → lunes 21
        self.assertEqual(sumar_habiles(D(2026, 9, 17), 1), D(2026, 9, 21))

    def test_habiles_entre(self):
        self.assertEqual(habiles_entre(D(2026, 7, 1), D(2026, 7, 8)), 5)
        self.assertEqual(habiles_entre(D(2026, 7, 8), D(2026, 7, 1)), -5)


class Tabla(unittest.TestCase):
    def test_plazos_de_revision(self):
        self.assertEqual(plazo_revision("edificacion"), 25)
        self.assertEqual(plazo_revision("edificacion", con_ri=True), 15)
        self.assertEqual(plazo_revision("edificacion", carga_1000=True), 50)
        self.assertEqual(plazo_revision("recepcion", con_ri=True, carga_1000=True), 30)
        self.assertEqual(plazo_revision("obra_menor", con_ri=True), 15)

    def test_tipo_desconocido(self):
        with self.assertRaises(ValueError):
            plazo_revision("loteo")


class Expediente(unittest.TestCase):
    INGRESO = D(2026, 7, 1)  # miércoles

    def test_hitos_basicos(self):
        p = calcular(self.INGRESO, hoy=D(2026, 7, 2))
        self.assertTrue(p.aplica)
        self.assertEqual(p.hito("admisibilidad").fecha, D(2026, 7, 8))
        self.assertEqual(p.hito("revision").fecha, D(2026, 8, 6))  # 25 hábiles, salta el 16-07
        self.assertEqual((p.etapa, p.pelota, p.semaforo), ("admisibilidad", "DOM", "verde"))
        self.assertEqual(p.habiles_restantes, 24)

    def test_con_revisor_independiente(self):
        p = calcular(self.INGRESO, hoy=D(2026, 7, 2), con_ri=True)
        self.assertEqual(p.hito("revision").fecha, D(2026, 7, 23))

    def test_ingreso_en_dia_inhabil(self):
        p = calcular(D(2026, 7, 4), hoy=D(2026, 7, 6))  # sábado
        self.assertEqual(p.hito("ingreso").fecha, D(2026, 7, 6))
        self.assertIn("DDU 484", p.hito("ingreso").nota)

    def test_amarillo_y_rojo(self):
        self.assertEqual(calcular(self.INGRESO, hoy=D(2026, 7, 31)).semaforo, "amarillo")
        p = calcular(self.INGRESO, hoy=D(2026, 8, 10))
        self.assertEqual(p.semaforo, "rojo")
        self.assertEqual(p.hito("silencio_disponible").fecha, D(2026, 8, 7))
        self.assertTrue(any("silencio negativo" in a for a in p.alertas))

    def test_observaciones_pasan_la_pelota_al_titular(self):
        p = calcular(self.INGRESO, hoy=D(2026, 7, 25), fecha_acta=D(2026, 7, 20))
        self.assertEqual((p.etapa, p.pelota), ("observado", "titular"))
        self.assertEqual(p.hito("subsanar").fecha, D(2026, 9, 18))  # 60 corridos
        self.assertEqual(p.vence, D(2026, 9, 18))
        self.assertIsNone(p.hito("silencio_disponible"))

    def test_segunda_revision(self):
        p = calcular(self.INGRESO, hoy=D(2026, 8, 20), con_ri=True,
                     fecha_acta=D(2026, 7, 20), fecha_respuesta=D(2026, 8, 3))
        h = p.hito("segunda_revision")
        self.assertEqual(h.fecha, D(2026, 8, 24))
        self.assertTrue(h.por_verificar)
        self.assertEqual((p.etapa, p.pelota), ("segunda revisión", "DOM"))

    def test_resuelto(self):
        p = calcular(self.INGRESO, hoy=D(2026, 9, 1), fecha_resolucion=D(2026, 8, 1))
        self.assertEqual((p.etapa, p.pelota), ("resuelto", "nadie"))

    def test_silencio_y_reclamacion(self):
        p = calcular(self.INGRESO, hoy=D(2026, 8, 20), fecha_silencio=D(2026, 8, 10))
        self.assertEqual(p.hito("reclamacion").fecha, D(2026, 9, 9))
        self.assertEqual((p.etapa, p.pelota), ("silencio negativo", "titular"))


class Inadmisibilidad(unittest.TestCase):
    INGRESO = D(2026, 7, 1)

    def test_dentro_de_plazo_detiene_el_expediente(self):
        p = calcular(self.INGRESO, hoy=D(2026, 7, 10), fecha_inadmisibilidad=D(2026, 7, 8))
        self.assertEqual((p.etapa, p.pelota, p.semaforo), ("inadmisible", "titular", "rojo"))
        self.assertIsNone(p.hito("revision"))
        self.assertIn("118 bis", p.hito("inadmisible").nota)

    def test_fuera_de_plazo_ya_estaba_acogida(self):
        p = calcular(self.INGRESO, hoy=D(2026, 7, 10), fecha_inadmisibilidad=D(2026, 7, 9))
        self.assertEqual(p.etapa, "en revisión")
        self.assertEqual(p.pelota, "DOM")
        self.assertTrue(p.hito("inadmisible_tardia").por_verificar)
        self.assertTrue(any("acogida a trámite" in a for a in p.alertas))

    def test_acta_durante_admisibilidad_avisa(self):
        p = calcular(self.INGRESO, hoy=D(2026, 7, 10), fecha_acta=D(2026, 7, 6))
        self.assertTrue(any("no puede pedir correcciones" in a for a in p.alertas))

    def test_pasado_el_quinto_dia_queda_en_revision(self):
        self.assertEqual(calcular(self.INGRESO, hoy=D(2026, 7, 9)).etapa, "en revisión")


class Aplicacion(unittest.TestCase):
    def test_regimen_anterior(self):
        p = calcular(D(2026, 6, 23), hoy=D(2026, 7, 1))
        self.assertFalse(p.aplica)
        self.assertEqual(p.semaforo, "gris")

    def test_vigencia_desde_el_24_de_junio(self):
        self.assertTrue(calcular(D(2026, 6, 24), hoy=D(2026, 7, 1)).aplica)

    def test_tramites_excluidos(self):
        p = calcular(D(2026, 7, 1), hoy=D(2026, 7, 2), tramite="anteproyecto")
        self.assertFalse(p.aplica)
        self.assertIn("Tabla N°3", p.motivo)

    def test_a_dict_serializable(self):
        import json
        json.dumps(calcular(D(2026, 7, 1), hoy=D(2026, 8, 10)).a_dict())


if __name__ == "__main__":
    unittest.main()
