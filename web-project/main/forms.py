from django import forms
from .models import Tags, Dishes


class TagForm(forms.ModelForm):
    class Meta:
        model = Tags
        fields = ['name']


class DishUploadForm(forms.ModelForm):
    class Meta:
        model = Dishes
        fields = ['image', 'nutrition_file']


class DishForm(forms.ModelForm):
    class Meta:
        model = Dishes
        fields = ['name', 'description', 'price', 'weight', 'category', 'feature', 'is_available', 'promotion', 'tags']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'tags': forms.CheckboxSelectMultiple(),
        }
