
from django.db import models
from django.conf import settings
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django.utils import timezone


class Estudante(models.Model):

    matricula = models.CharField(
        max_length=14,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^\d{14}$',
                message='A matrícula deve conter exatamente 14 dígitos.'
            )
        ]
    )

    nome = models.CharField(max_length=150)

    data_nascimento = models.DateField()

    curso = models.CharField(max_length=100)
    
    NECESSIDADES = [
        ('DEFICIENCIA_VISUAL', 'Deficiência visual'),
        ('DEFICIENCIA_AUDITIVA', 'Deficiência auditiva'),
        ('DEFICIENCIA_FISICA', 'Deficiência física'),
        ('DEFICIENCIA_INTELECTUAL', 'Deficiência intelectual'),
        ('TEA', 'Transtorno do Espectro Autista (TEA)'),
        ('ALTAS_HABILIDADES', 'Altas habilidades/superdotação'),
        ('MULTIPLAS_DEFICIENCIAS', 'Múltiplas deficiências'),
    ]

    necessidade = models.CharField(
        max_length=30,
        choices=NECESSIDADES
    )


    ativo = models.BooleanField(default=True)

    docentes = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='estudantes_aee',
        blank=True
    )

    def clean(self):
        super().clean()

        if (
            self.data_nascimento
            and self.data_nascimento > timezone.localdate()
        ):
            raise ValidationError({
                'data_nascimento':
                    'A data de nascimento não pode ser futura.'
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.matricula} - {self.nome}'




class PEI(models.Model):

    SITUACOES = [
        ('RASCUNHO', 'Rascunho'),
        ('EM_ANALISE', 'Em análise'),
        ('APROVADO', 'Aprovado'),
        ('DEVOLVIDO', 'Devolvido'),
    ]

    estudante = models.ForeignKey(
        Estudante,
        on_delete=models.CASCADE,
        related_name='peis'
    )

    periodo = models.CharField(max_length=20)

    objetivos = models.TextField()

    adaptacoes = models.TextField()

    situacao = models.CharField(
        max_length=20,
        choices=SITUACOES,
        default='RASCUNHO'
    )

    versao = models.PositiveIntegerField(default=1)

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='peis_criados'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['estudante', 'periodo', 'versao'],
                name='unique_pei_estudante_periodo_versao'
            )
        ]

    def clean(self):
        super().clean()

        # Impede alterações em PEIs já aprovados
        if self.pk:
            original = PEI.objects.get(pk=self.pk)

            if original.situacao == 'APROVADO':
                campos = [
                    'estudante_id',
                    'periodo',
                    'objetivos',
                    'adaptacoes',
                    'situacao',
                    'versao',
                    'autor_id',
                ]

                for campo in campos:
                    if getattr(self, campo) != getattr(original, campo):
                        raise ValidationError(
                            'PEIs aprovados não podem ser alterados. '
                            'Crie uma nova versão.'
                        )

        if not self.estudante_id or not self.periodo:
            return

        anteriores = PEI.objects.filter(
            estudante_id=self.estudante_id,
            periodo=self.periodo
        )

        if self.pk:
            anteriores = anteriores.exclude(pk=self.pk)

        if not self.pk:

            if self.versao == 1 and anteriores.exists():
                raise ValidationError(
                    'Já existe um PEI para este estudante e período.'
                )

            if self.versao > 1:
                ultima_versao = anteriores.order_by('-versao').first()

                if ultima_versao is None:
                    raise ValidationError(
                        'Não existe uma versão anterior do PEI.'
                    )

                if ultima_versao.situacao != 'APROVADO':
                    raise ValidationError(
                        'A versão anterior precisa estar aprovada.'
                    )

                if self.versao != ultima_versao.versao + 1:
                    raise ValidationError(
                        'A nova versão deve seguir a sequência anterior.'
                    )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f'PEI - {self.estudante.nome} - '
            f'{self.periodo} - v{self.versao}'
        )




class HistoricoPEI(models.Model):

    pei = models.ForeignKey(
        PEI,
        on_delete=models.CASCADE,
        related_name='historicos'
    )

    situacao_anterior = models.CharField(max_length=20)

    situacao_nova = models.CharField(max_length=20)

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='historicos_pei'
    )

    data_hora = models.DateTimeField(auto_now_add=True)

    justificativa = models.TextField(blank=True)

    def __str__(self):
        return f'Histórico do PEI {self.pei.id}'



class Acompanhamento(models.Model):

    estudante = models.ForeignKey(
        Estudante,
        on_delete=models.CASCADE,
        related_name='acompanhamentos'
    )

    data = models.DateField()

    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='acompanhamentos_criados'
    )

    orientacao_pedagogica = models.TextField()

    observacao_sigilosa = models.TextField(blank=True)

    def clean(self):
        super().clean()

        if self.data and self.data > timezone.localdate():
            raise ValidationError({
                'data': 'A data do acompanhamento não pode ser futura.'
            })

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        ordering = ['-data', '-id']

    def __str__(self):
        return f'Acompanhamento - {self.estudante.nome}'
