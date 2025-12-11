from django import forms

from shopapp2.models import Product, Order

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = '__all__'

    def clean_name(self): # Фронтэнд валидация
        name = self.cleaned_data.get('name')
        if name.isdigit():
            raise forms.ValidationError("Название не может состоять только из цифр.")
        return name

    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get('name')
        description = cleaned_data.get('description')

        if name and description and name.lower() in description.lower():
            self.add_error('description', "Описание не должно содержать название продукта.")

        return cleaned_data

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = '__all__'

class JSONImportForm(forms.Form):
    json_file = forms.FileField()