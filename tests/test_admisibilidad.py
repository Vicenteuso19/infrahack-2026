"""Chequeo previo de admisibilidad (DDU 555 §3.2, OGUC 5.1.6). Sin red ni claves."""
from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from proyecto.admisibilidad import (Documento, norm_direccion, norm_propietario, norm_rol,
                                    referencia_de_ficha, revisar)
from proyecto.ficha import Ficha

INGRESO = date(2026, 12, 10)
PREDIO = {"rol": "1234-5", "direccion": "Av. Los Leones 123", "propietario": "Inmobiliaria Andes SpA"}


def expediente(**cambios) -> list[Documento]:
    """Expediente completo y consistente; `cambios` reemplaza documentos por tipo (None lo saca)."""
    base = {
        "solicitud": Documento("solicitud", firmas={"propietario", "arquitecto"}, **PREDIO),
        "cip": Documento("cip", vence=date(2027, 6, 1), **PREDIO),
        "formulario_ine": Documento("formulario_ine"),
        "factibilidad_sanitaria": Documento("factibilidad_sanitaria", vence=date(2027, 3, 1),
                                            rol="1234-5", direccion="Avenida Los Leones N° 123"),
        "planos_arquitectura": Documento("planos_arquitectura", firmas={"arquitecto"}, rol="01234-005"),
        "cuadro_superficies": Documento("cuadro_superficies", firmas={"arquitecto"}),
        "proyecto_calculo": Documento("proyecto_calculo", firmas={"calculista"}),
        "especificaciones_tecnicas": Documento("especificaciones_tecnicas", firmas={"arquitecto"}),
        "topografia": Documento("topografia"),
        "plano_accesibilidad": Documento("plano_accesibilidad", firmas={"arquitecto"}),
        "proyecto_telecomunicaciones": Documento("proyecto_telecomunicaciones"),
        "comprobante_seim": Documento("comprobante_seim", direccion="avenida los leones 123"),
    }
    base.update(cambios)
    return [d for d in base.values() if d is not None]


class Normalizacion(unittest.TestCase):
    def test_rol(self):
        self.assertEqual(norm_rol("01234 - 005"), "1234-5")

    def test_direccion(self):
        self.assertEqual(norm_direccion("Avenida Los Leones N° 123"), norm_direccion("av. los leones #123"))
        self.assertNotEqual(norm_direccion("Av. Los Leones 123"), norm_direccion("Av. Los Leones 125"))

    def test_propietario(self):
        self.assertEqual(norm_propietario("Inmobiliaria Andes S.A."), norm_propietario("INMOBILIARIA ANDES"))
        self.assertEqual(norm_propietario("Inmobiliaria Ándes SpA"), "inmobiliaria andes")


class Revision(unittest.TestCase):
    def test_expediente_completo_es_admisible(self):
        r = revisar(expediente(), INGRESO, **PREDIO)
        self.assertTrue(r.admisible, [vars(h) for h in r.hallazgos])
        self.assertEqual(r.hallazgos, [])

    def test_falta_imiv_es_inadmisible(self):
        r = revisar(expediente(comprobante_seim=None), INGRESO, **PREDIO)
        self.assertFalse(r.admisible)
        h = r.hallazgos[0]
        self.assertEqual((h.causal, h.fuente), ("falta", "DDU 555 §4"))
        self.assertIn("SEIM", h.titulo)

    def test_certificado_no_imiv_reemplaza_al_seim(self):
        r = revisar(expediente(comprobante_seim=None, certificado_no_imiv=Documento("certificado_no_imiv")),
                    INGRESO, **PREDIO)
        self.assertTrue(r.admisible)

    def test_factibilidad_de_otro_predio(self):
        otra = Documento("factibilidad_sanitaria", nombre="Factibilidad Aguas Andinas", rol="1234-6")
        r = revisar(expediente(factibilidad_sanitaria=otra), INGRESO, **PREDIO)
        self.assertFalse(r.admisible)
        h = r.hallazgos[0]
        self.assertEqual((h.causal, h.documento), ("no_corresponde", "Factibilidad Aguas Andinas"))
        self.assertIn("1234-6", h.detalle)

    def test_propietario_distinto(self):
        sol = Documento("solicitud", firmas={"propietario", "arquitecto"}, propietario="Otra Inmobiliaria Ltda.")
        r = revisar(expediente(solicitud=sol), INGRESO, **PREDIO)
        self.assertEqual([h.causal for h in r.hallazgos], ["no_corresponde"])

    def test_cip_vencido(self):
        r = revisar(expediente(cip=Documento("cip", vence=date(2026, 12, 1), **PREDIO)), INGRESO, **PREDIO)
        self.assertFalse(r.admisible)
        self.assertIn("Venció el 01-12-2026", r.hallazgos[0].detalle)

    def test_falta_firma(self):
        sol = Documento("solicitud", firmas={"arquitecto"}, **PREDIO)
        r = revisar(expediente(solicitud=sol), INGRESO, **PREDIO)
        self.assertFalse(r.admisible)
        self.assertIn("propietario", r.hallazgos[0].detalle)

    def test_requisitos_condicionales(self):
        r = revisar(expediente(), INGRESO, con_ri=True, tiene_ascensor=True, **PREDIO)
        faltan = {h.titulo for h in r.hallazgos}
        self.assertEqual(faltan, {"Informe del Revisor Independiente", "Carpeta de ascensores"})

    def test_sin_datos_del_proyecto_compara_contra_el_cip(self):
        planos = Documento("planos_arquitectura", firmas={"arquitecto"}, rol="999-1")
        r = revisar(expediente(planos_arquitectura=planos), INGRESO)
        self.assertEqual(len(r.hallazgos), 1)
        self.assertIn("en el CIP", r.hallazgos[0].detalle)

    def test_sin_nada_para_comparar_avisa(self):
        docs = [Documento(d.tipo, firmas=d.firmas, vence=d.vence) for d in expediente()]
        r = revisar(docs, INGRESO)
        self.assertTrue(r.admisible)
        self.assertEqual([h.causal for h in r.hallazgos], ["aviso"])

    def test_a_dict(self):
        import json
        json.dumps(revisar(expediente(cip=None), INGRESO, **PREDIO).a_dict())


class DesdeLaFicha(unittest.TestCase):
    def test_referencia_de_ficha(self):
        f = Ficha()
        f.registrar("rol_sii", "1234-5", "arquitecto")
        f.registrar("direccion", "Av. Los Leones 123", "arquitecto")
        self.assertEqual(referencia_de_ficha(f), {"rol": "1234-5", "direccion": "Av. Los Leones 123"})


if __name__ == "__main__":
    unittest.main()
