from django.shortcuts import render,redirect,get_object_or_404

from django.views.generic import View, TemplateView, FormView

from diet_app.forms import SignUpForm,OtpVerificationForm,LoginForm,UserProfileForm,FoodLogForm,FoodLogImageForm

from diet_app.models import UserOtp,User,UserProfile,FoodLog

from django.contrib import messages

from random import randint

from django.contrib.auth import authenticate,login,logout

from django.core.mail import send_mail

from django.utils import timezone
from datetime import timedelta

from django.db.models import Sum

import pytz

from diet_app.decorator import signin_required

from django.utils.decorators import method_decorator

import google.generativeai as genai
import time
import os
from PIL import Image

def generate_otp(user_id):

    otp = randint(10000,100000)

    otp+=user_id

    return str(otp)




class SignUpView(View):

    template_name = "register.html"

    form_class = SignUpForm

    def get(self,request,*args,**kwargs):

        form_instance = self.form_class()

        return render(request,self.template_name,{"form":form_instance})
    
    def post(self,request,*args,**kwargs):

        form_data = request.POST

        form_instance = self.form_class(form_data)

        if form_instance.is_valid():

            user_instance = form_instance.save(commit=False)

            user_instance.is_active = False

            user_instance.save()

            otp = generate_otp(user_instance.id)

            UserOtp.objects.create(owner=user_instance,otp=otp)

            send_mail(
                "diet_lense otp verification",
                f"your otp {otp}",
                "basilpaulthurkada@gmail.com",
                [
                    user_instance.email
                ],
                fail_silently=True
            )

            # logic for sending email
            # phone #333

            messages.success(request,"otp has been send ....")

            return redirect("otp-verify")
        
        messages.error(request,"failed to create account ")
        
        return render(request,self.template_name,{"form":form_instance})
    
class OtpVerificationView(View):

    template_name = "otp-verify.html"

    form_class = OtpVerificationForm

    def get(self, request, *args, **kwargs):

        form_instance = self.form_class()

        return render(request, self.template_name, {"form": form_instance})
    
    def post(self,request,*args,**kwargs):


        form_data = request.POST

        form_instance = self.form_class(form_data)

        if form_instance.is_valid():

            validated_data= form_instance.cleaned_data

            otp = validated_data.get("otp")

            try:
                otp_object = get_object_or_404(UserOtp,otp=otp)

                user_object = otp_object.owner

                user_object.is_varified = True

                user_object.is_active = True

                user_object.save()

                otp_object.delete()

                messages.success(request,"otp has been verified")
            
                return redirect("signin")
        
            except:
        
                messages.error(request,"invalid otp")
        
                return render(request,self.template_name,{"form" : form_instance})

        return redirect("otp-verify")
    
class SignInView(FormView):
    
    template_name = "login.html"
    
    form_class = LoginForm
    
    # def get(self,request,*args,**kwargs):
        
    #     form_instance = self.form_class()

    #     return render(request,self.template_name,{"form":form_instance}) 
    
    def post(self,request,*args,**kwargs):
        
        form_data = request.POST
        
        form_instance = self.form_class(form_data)
        
        if form_instance.is_valid():
            
            validated_data = form_instance.cleaned_data
            
            u_name = validated_data.get("username")
            
            pwd = validated_data.get("password")
            
            user_object = authenticate(request,username= u_name,password = pwd)
            
            if user_object:
                
                login(request,user_object)
                
                messages.success(request,"authencated comleed")
                
                # if request.user.profile.filter(owner= request.user).exists():                    
                return redirect("index" if UserProfile.objects.filter(owner=request.user).exists() else "profile-create")
                
                # else:
                    
                #     return redirect("profile-create")
                
            # return redirect("profile-create")
            
        messages.error(request,"invalid credential")
        
        return render(request,self.template_name,{"form" : form_instance})



from random import randint

otp = randint(10000,100000)






def calculate_bmr(height_cm, weight_kg, age, activity_level, gender):
   

    # Mifflin–St Jeor Equation
    if gender.lower() == 'male':
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    elif gender.lower() == 'female':
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    else:
        raise ValueError("Gender must be 'male' or 'female'.")

    # Activity multipliers
    activity_multipliers = {
        '1.2': 1.2,          # Little or no exercise
        '1.35': 1.35,        # Light exercise 1-3 days/week (aligns with model choices)
        '1.55': 1.55,        # Moderate exercise 3-5 days/week
        '1.725': 1.725,      # Hard exercise 6-7 days/week
        '1.9': 1.9           # Very hard exercise & physical job
    }

    if str(activity_level) not in activity_multipliers:
        raise ValueError("Invalid activity level.")

    tdee = bmr * activity_multipliers[str(activity_level)]  # Total Daily Energy Expenditure

    return {"BMR": round(bmr, 2), "TDEE": round(tdee, 2)}


# print(calculate_bmr(164,66,22,"1.2","male"))

@method_decorator(signin_required,name="dispatch")
class UserProfileCreateView(View):
    
    template_name = "profile-create.html"
    
    form_class = UserProfileForm
    
    def get(self,request,*args,**kwargs):
    
        form_instance = self.form_class()

        return render(request,self.template_name,{"form":form_instance})
    
    def post(self,request,*args,**kwargs):
        
        form_data = request.POST
        
        form_instance = self.form_class(form_data)
        
        if form_instance.is_valid():
            
            validated_data = form_instance.cleaned_data
            
            height = validated_data.get("height")

            weight = validated_data.get("weight")

            age= validated_data.get("age")

            gender = validated_data.get("gender")

            activity_level = validated_data.get("activity_level")           

            tdee=calculate_bmr(height,weight,age,activity_level,gender).get("TDEE")

            # print(tdee)
            
            form_instance.instance.owner = request.user
            
            form_instance.instance.bmr = tdee
            
            form_instance.save()  #it is used for model form
            
            messages.success(request,"profile is created successfully")
            
            return redirect("index")
            
        else:
            
            messages.error(request,"failed to create profile")
            
            
            # UserProfile.objects.create(**validated_data,owner=request.user,bmr=tdee)
            
        return render(request,self.template_name,{"form":form_instance})
    
    
@method_decorator(signin_required,name="dispatch")    
class  IndexView(TemplateView):
    
    template_name = "index.html"
    
    def get(self,request,*args,**kwargs):
        
        return render(request,self.template_name)
    
@method_decorator(signin_required,name="dispatch")    
class ProfileDetailView(View):
    
    template_name = "profile-details.html"
    
    
    def get(self,request,*args,**kwargs):
        
        if UserProfile.objects.filter(owner = request.user).exists():
        
            qs = UserProfile.objects.get(owner = request.user)
            
            return render(request,self.template_name,{"profile" : qs})
        
        else:
            
            messages.error(request,"profile not yet created")
            
            return redirect("signin")
        
@method_decorator(signin_required,name="dispatch")
class FoodLogCreateView(FormView):
    
    template_name = "food-entry.html"
    
    form_class = FoodLogForm
    
    
    def post(self,request,*args,**kwargs):
        
        
        form_data = request.POST
        
        form_instance = self.form_class(form_data)
        
        if form_instance.is_valid():
            
            # validated_data = form_instance.cleaned_data
            
            # FoodLog.objects.create(**validated_data,owner=request.user)
            
            form_instance.instance.owner = request.user
            
            form_instance.save()
            
            messages.success(request,"food log has been added")
          
            return redirect("add-food")  
        
        messages.error(request,"failed to add")
        
        return render(request,self.template_name,{"form": form_instance})
    
    
@method_decorator(signin_required,name="dispatch")    
class DailySummaryView(View):

    template_name = "daily-summary.html"

    def get(self,request,*args,**kwargs):

        # Compute today's range in IST, convert to UTC for DB filtering
        tz = pytz.timezone("Asia/Kolkata")
        now_ist = timezone.now().astimezone(tz)
        start_local = now_ist.replace(hour=0, minute=0, second=0, microsecond=0)
        end_local = start_local + timedelta(days=1)
        start_utc = start_local.astimezone(pytz.UTC)
        end_utc = end_local.astimezone(pytz.UTC)

        qs=FoodLog.objects.filter(owner=request.user, created_at__gte=start_utc, created_at__lt=end_utc)
        
        total_calorie = 0

        balance = request.user.profile.bmr
        
        meal_type_summary = qs.values("meal_type").annotate(total=Sum("calories"))
        
        print(meal_type_summary)
        if qs.exists():

            total_calorie =qs.values("calories").aggregate(total=Sum("calories")).get("total")

            balance = request.user.profile.bmr - total_calorie

            achievement = (total_calorie / request.user.profile.bmr) * 100 if request.user.profile.bmr else 0

            meal_summary_list = []
            for summary in meal_type_summary:
                meal_total = summary.get("total") or 0
                percentage = (meal_total / total_calorie) * 100 if total_calorie else 0
                meal_summary_list.append({
                    "meal_type": summary.get("meal_type"),
                    "total": meal_total,
                    "percentage": round(percentage, 2)
                })

            return render(request,self.template_name,{"data":qs,"consumed":total_calorie,"remaining":balance,"meal_summary":meal_summary_list, "achivement": round(achievement)})

        return render(request,self.template_name,{"data":qs,"consumed":total_calorie,"remaining":balance,"meal_summary":[], "achivement": 0})
    

@method_decorator(signin_required,name="dispatch")
class FoodLogDeleteView(View):

    def get(self,request,*args,**kwargs):
        
        id = kwargs.get("pk")

        food_log_object = get_object_or_404(FoodLog,id=id)

        food_log_object.delete()        

        messages.success(request," food log has been removed")

        return redirect("daily-summary")
    
    
@method_decorator(signin_required,name="dispatch")    
class FoodLogUpdateView(View):

    template_name = "food-log-update.html"

    form_class = FoodLogForm

    def get(self,request,*args,**kwargs):

        id = kwargs.get("pk")

        food_log_object = get_object_or_404(FoodLog,id=id)

        form_instance = self.form_class(instance=food_log_object)

        return render(request,self.template_name,{"form":form_instance})
    
    def post(self,request,*args,**kwargs):

        form_data = request.POST

        id = kwargs.get("pk")

        food_log_object = get_object_or_404(FoodLog,id=id)

        form_instance = self.form_class(form_data,instance=food_log_object)

        if form_instance.is_valid():

            form_instance.save()

            messages.success(request,"food log has been updated")

            return redirect("daily-summary")
        else:

            messages.error(request,"failed to update food log")

            return render(request,self.template_name,{"form":form_instance})


def process_food_image(image):
    
    # Configure the API with your key.
  api_key = os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY") or ""
  genai.configure(api_key=api_key) 

  # Specify the path to your image file.
  img_path = image

  # Open the image file using the Pillow library.
  img = Image.open(img_path) 

  # Load the Gemini 1.5 Flash model.
  if not api_key:
      # No API key configured, return safe defaults
      return {"calorie_low": "0", "calorie_high": "0", "food_name": "Unknown", "note": "No API key configured."}

  model = genai.GenerativeModel('gemini-1.5-flash',generation_config={'response_mime_type':'application/json'}) 

  # Define the prompt for the AI.
  prompt = "You are a nutrition expert. Identify the food in the image and estimate calories.get me response.txt with calorie_low, calorie_high, food name,and note as json."

  # Send the prompt and the image to the model and get a response.
  try:
      response = model.generate_content([prompt, img])
  except Exception:
      return {"calorie_low": "0", "calorie_high": "0", "food_name": "Unknown", "note": "Failed to process image."}

  # Print the response from the AI.
  # print("Bot:", response.text)
  import json

  try:
      data = json.loads(response.text)
  except Exception:
      data = {"calorie_low": "0", "calorie_high": "0", "food_name": "Unknown", "note": "Unable to parse AI response."}

  return data




def get_meal_type():
    
    tz = pytz.timezone("Asia/Kolkata")
    
    now = timezone.now().astimezone(tz)   # convert current UTC to IST
    
    hour = now.hour

    if 5 <= hour < 11:
        return "breakfast"
    elif 11 <= hour < 16:
        return "lunch"
    elif 16 <= hour < 19:
        return "snack"   # afternoon snack / tea time
    elif 19 <= hour <= 23:
        return "dinner"
    else:
        return "snack"   # midnight / early morning





@method_decorator(signin_required,name="dispatch")
class ImageProcessingView(FormView):


    template_name = "image-upload.html"

    form_class = FoodLogImageForm


    def post(self, request, *args, **kwargs):
        
        form_data = request.POST

        files = request.FILES

        form_instance = self.form_class(form_data,files=files)

        if form_instance.is_valid():

            form_instance.instance.owner = request.user

            food_log_object= form_instance.save()

            # print(food_log_object.picture.url)
            
            img_path = food_log_object.picture.path
            
            data = process_food_image(f"{img_path}")
            
            cal_low = int(data.get("calorie_low"))
            
            cal_high = int(data.get("calorie_high"))
            
            calories = int((cal_high+cal_low)/2)
            
            food_log_object.calories = calories
            
            food_log_object.name = data.get("food_name")
            
            food_log_object.notes = data.get("note")
            
            food_log_object.meal_type = get_meal_type()
            
            food_log_object.save()
            
            
            
            # calorie_low': '200', 'calorie_high': '300', 'food_name': 'Puttu', 'note': 'The calorie count is an estimate and can vary based on the ingredients and portion size.  Puttu is a South Indian breakfast dish made primarily from rice flour and coconut. The calorie range accounts for variations
            # in the amount of coconut and other additions.'}

            print(get_meal_type())
            
            print(data)
            
            return redirect("daily-summary")
        
        else:
           
            print("failed block")

            return render(request,self.template_name,{"form":form_instance}) 
        
        
@method_decorator(signin_required,name="dispatch")        
class SignOutView(View):

    def get(self,request,*args,**kwargs):

        logout(request)

        return redirect("signin")
            
            
    


    
    
            
            
            








    
    