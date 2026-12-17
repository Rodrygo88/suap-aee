from django import forms
from django.utils import timezone
from .models import Estudante, PEI, Acompanhamento


class EstudanteForm(forms.ModelForm):

    class Meta:
        model = Estudante
        fields = [
            'matricula',
            'nome',
            'data_nascimento',
            'curso',
            'necessidade',
            'docentes',
        ]

        widgets = {
            'data_nascimento': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }

    def clean_matricula(self):
        matricula = self.cleaned_data['matricula']

        if len(matricula) != 14 or not matricula.isdigit():
            raise forms.ValidationError(
                'A matrícula deve ter 14 dígitos.'
            )

        return matricula

    def clean_data_nascimento(self):
        data = self.cleaned_data['data_nascimento']

        if data > timezone.localdate():
            raise forms.ValidationError(
                'A data não pode ser futura.'
            )

        return data



class PEIForm(forms.ModelForm):

    estudante = forms.ModelChoiceField(
        queryset=Estudante.objects.filter(ativo=True),
        widget=forms.Select(attrs={
            'class': 'form-select'
        }),
        label='Estudante'
    )

    class Meta:
        model = PEI

        fields = [
            'estudante',
            'periodo',
            'objetivos',
            'adaptacoes',
        ]

        widgets = {
            'periodo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex.: 2026.1'
            }),

            'objetivos': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Descreva os objetivos do PEI'
            }),

            'adaptacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Descreva as adaptações necessárias'
            }),
        }


class DevolucaoPEIForm(forms.Form):

    justificativa = forms.CharField(
        label='Justificativa da devolução',
        required=True,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Informe o motivo da devolução'
        })
    )

class PEIEdicaoForm(forms.ModelForm):

    class Meta:
        model = PEI
        fields = [
            'objetivos',
            'adaptacoes',
        ]

        widgets = {
            'objetivos': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
            }),

            'adaptacoes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
            }),
        }


class AcompanhamentoForm(forms.ModelForm):

    class Meta:
        model = Acompanhamento
        fields = [
            'estudante',
            'data',
            'orientacao_pedagogica',
            'observacao_sigilosa',
        ]

        widgets = {
            'data': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'estudante': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'orientacao_pedagogica': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4}
            ),
            'observacao_sigilosa': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 4}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['estudante'].queryset = (
            Estudante.objects.filter(ativo=True)
        )
