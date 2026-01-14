from django import forms


class PhoneForm(forms.Form):
    phone = forms.CharField(label="Введите номер телефона", max_length=15)


class CodeForm(forms.Form):
    code = forms.CharField(label="Код подтверждения", max_length=4)


class ActivateInviteForm(forms.Form):
    invite_code = forms.CharField(max_length=6, label="Введите инвайт-код")

    def clean_invite_code(self):
        code = self.cleaned_data.get("invite_code")
        if len(code) != 6:
            raise forms.ValidationError("Код должен состоять из 6 символов")
        return code
