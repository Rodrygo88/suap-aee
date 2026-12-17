
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from aee.models import Estudante


class Command(BaseCommand):
    help = 'Popula o banco de dados com dados de teste'

    def handle(self, *args, **kwargs):

        equipe, _ = Group.objects.get_or_create(name='equipe_aee')
        coordenacao, _ = Group.objects.get_or_create(name='coordenacao_aee')
        docente, _ = Group.objects.get_or_create(name='docente')

        usuarios = {}

        dados = [
            ('aee1', equipe),
            ('coord1', coordenacao),
            ('prof1', docente),
            ('prof2', docente),
        ]

        for username, grupo in dados:
            usuario, criado = User.objects.get_or_create(
                username=username
            )

            usuario.set_password('prova123')
            usuario.save()

            usuario.groups.add(grupo)
            usuarios[username] = usuario

        estudantes = [
            {
                'matricula': '20260000000001',
                'nome': 'Ana Silva',
                'data_nascimento': '2010-05-10',
                'curso': 'Ensino Fundamental',
                'necessidade': 'TEA',
                'ativo': True,
            },
            {
                'matricula': '20260000000002',
                'nome': 'Pedro Santos',
                'data_nascimento': '2011-03-15',
                'curso': 'Ensino Fundamental',
                'necessidade': 'DEFICIENCIA_VISUAL',
                'ativo': True,
            },
            {
                'matricula': '20260000000003',
                'nome': 'Maria Oliveira',
                'data_nascimento': '2009-08-20',
                'curso': 'Ensino Fundamental',
                'necessidade': 'DEFICIENCIA_AUDITIVA',
                'ativo': True,
            },
            {
                'matricula': '20260000000004',
                'nome': 'João Costa',
                'data_nascimento': '2010-11-12',
                'curso': 'Ensino Fundamental',
                'necessidade': 'DEFICIENCIA_FISICA',
                'ativo': True,
            },
            {
                'matricula': '20260000000005',
                'nome': 'Lucas Souza',
                'data_nascimento': '2008-02-18',
                'curso': 'Ensino Médio',
                'necessidade': 'ALTAS_HABILIDADES',
                'ativo': False,
            },
        ]

        for dados_estudante in estudantes:
            estudante, criado = Estudante.objects.update_or_create(
                matricula=dados_estudante['matricula'],
                defaults=dados_estudante
            )
            estudante.docentes.remove(usuarios['prof1'])

        primeiro = Estudante.objects.get(
            matricula='20260000000001'
        )

        primeiro.docentes.add(usuarios['prof1'])

        self.stdout.write(
            self.style.SUCCESS(
                'Dados de teste cadastrados com sucesso!'
            )
        )
