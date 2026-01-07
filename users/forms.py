from django import forms


class PhoneForm(forms.Form):
    phone = forms.CharField(label="Номер телефона", max_length=15)


class CodeForm(forms.Form):
    code = forms.CharField(label="Код подтверждения", max_length=4)
