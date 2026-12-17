
from django import forms
from .models import Estudante
from django.utils import timezone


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
