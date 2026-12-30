"""Simula a pasta pessoal em diretório temporário. Rode com python3 -IB."""
import datetime
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from auditar import auditar, CATEGORIAS, FERRAMENTAS


class Auditoria(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.raiz = self.home / 'Documents/IAs'
        self.base = self.home / 'Library/Application Support/OrganizadorIAs'
        self.base.mkdir(parents=True)
        for ia in FERRAMENTAS:
            for categoria in CATEGORIAS:
                (self.raiz / ia / categoria).mkdir(parents=True)
        (self.raiz / 'Compartilhados').mkdir()
        (self.raiz / '00-Guia.txt').write_text('guia de teste')
        self.original = self.home / 'Estudos'
        self.original.mkdir()
        self.link = self.raiz / 'Compartilhados/Curso'
        self.link.symlink_to(self.original)
        self.copia = self.raiz / 'Claude-Code/Chats/Recebidos/Resumo.md'
        self.copia.parent.mkdir()
        self.copia.write_bytes(b'resumo')
        self.indice = self.raiz / '01-Indice.txt'
        self.indice.write_text('Claude-Code/Chats/Recebidos  [local]\n'
                               'Claude-Code/Chats/Recebidos/Resumo.md  [local]\n'
                               'Compartilhados/Curso  ->  ~/Estudos\n')
        registro = {'marca': [self.copia.stat().st_ino, 6, 0, 0],
                    'sha256': hashlib.sha256(self.copia.read_bytes()).hexdigest()}
        estado = {'indice': hashlib.sha256(self.indice.read_bytes()).hexdigest(),
                  'destinos': {'teste': registro}}
        (self.base / 'estado.json').write_text(json.dumps(estado))
        self.ciclo = self.base / 'ultima-execucao.json'
        self.ciclo.write_text(json.dumps(dict(hora=datetime.datetime.now().isoformat(),
                                               registros=3, conflitos_pendentes=0)))

    def verificar(self):
        return auditar(self.home, atalhos=True, copias=True)

    def test_integra_sem_escrita(self):
        def retrato():
            return {p: p.lstat().st_mtime_ns for p in self.home.rglob('*')}
        antes = retrato()
        r = self.verificar()
        self.assertEqual(r['avisos'], {})
        self.assertEqual((r['pastas_de_24'], r['destinos_confirmados'], r['hashes_confirmados']),
                         (24, 1, 1))
        self.assertEqual(antes, retrato())

    def test_destino_ausente(self):
        self.original.rmdir()
        self.assertIn('atalhos_sem_destino', self.verificar()['avisos'])

    def test_copia_modificada(self):
        self.copia.write_bytes(b'outros')
        self.assertIn('hashes_ausentes_ou_divergentes', self.verificar()['avisos'])
        self.assertIsNone(auditar(self.home)['hashes_confirmados'])

    def test_copia_ausente(self):
        self.copia.unlink()
        r = self.verificar()
        self.assertIn('hashes_ausentes_ou_divergentes', r['avisos'])
        self.assertIn('indice_diverge_do_disco', r['avisos'])
        self.assertFalse(self.copia.exists())

    def test_indice_editado(self):
        self.indice.write_text('manual')
        self.assertIn('indice_diverge_do_estado', self.verificar()['avisos'])
        self.assertEqual(self.indice.read_text(), 'manual')

    def test_area_protegida(self):
        self.link.unlink()
        self.link.symlink_to(self.raiz / 'Arquivo/privado')
        lstat = Path.lstat
        def protegido(p):
            self.assertNotIn('Arquivo', p.parts)
            return lstat(p)
        with patch.object(Path, 'lstat', protegido):
            self.assertIn('atalhos_nao_verificaveis', self.verificar()['avisos'])

    def test_pasta_redirecionada(self):
        categoria = self.raiz / 'Codex/Skills'
        categoria.rmdir()
        categoria.symlink_to(self.original)
        self.assertEqual(self.verificar()['pastas_de_24'], 23)

    def test_conflito_e_ciclo_antigo(self):
        self.ciclo.write_text(json.dumps(dict(hora='2001-01-01T10:00:00', registros=3,
                                              conflitos_pendentes=2, downloads_sem_acesso=1)))
        avisos = self.verificar()['avisos']
        self.assertEqual(avisos['conflitos_pendentes'], 2)
        self.assertIn('rever_horario_do_ciclo_ou_repouso', avisos)
        self.assertIn('downloads_sem_acesso', avisos)


if __name__ == '__main__':
    unittest.main()
