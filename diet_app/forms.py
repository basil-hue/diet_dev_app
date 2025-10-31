

from django import forms

from django.contrib.auth.forms import UserCreationForm

from diet_app.models import User,UserProfile,FoodLog

class SignUpForm(UserCreationForm):


    class Meta:

        model=User

        fields =["username","email","password1","password2","phone"]

class OtpVerificationForm(forms.Form):

    otp = forms.CharField()
    
    
# loginForm

class LoginForm(forms.Form):
    
    username = forms.CharField()

    password = forms.CharField(widget=forms.PasswordInput())
    
    
class UserProfileForm(forms.ModelForm):
    
    class Meta:
        
        model = UserProfile
        
        exclude = ("owner","bmr")
        
class FoodLogForm(forms.ModelForm):
    name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., Grilled Chicken Breast'
        })
    )
    
    meal_type = forms.ChoiceField(
        choices=FoodLog.MEAL_TYPE_OPTIONS,
        widget=forms.Select(attrs={'class': 'form-control form-select'})
    )
    
    calories = forms.IntegerField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter calories',
            'min': '0',
            'max': '5000'
        })
    )
    
    serving_size = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., 100g'
        })
    )
    
    picture = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )
    
    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': '3',
            'placeholder': 'Any additional information...'
        })
    )
    
    class Meta:
        
        model = FoodLog
        
        exclude = ("owner","created_at")
        
        
 