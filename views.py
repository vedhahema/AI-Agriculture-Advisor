import os
import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
import google.generativeai as genai
from PIL import Image

def landing(request):
    return render(request, 'landing.html')

def change_language(request):
    if request.method == 'POST':
        lang = request.POST.get('language')
        if lang:
            request.session['language'] = lang
        
        # If trying to login, just redirect back to login page
        next_url = request.POST.get('next', 'login')
        if next_url == 'login' or next_url == '/login/':
            return redirect('login')
            
        return redirect(request.META.get('HTTP_REFERER', 'dashboard'))
    return redirect('landing')

def login_view(request):
    error_msg = None
    if request.method == 'POST':
        if 'language' in request.POST:
            # Dropdown changed, language is saved via change_language view if handled via form, but here for AJAX/inline
            request.session['language'] = request.POST.get('language')
            
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            # Check if user exists by email, map back to username
            try:
                user_obj = User.objects.get(email=username)
                username = user_obj.username
            except User.DoesNotExist:
                pass
                
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('dashboard')
            else:
                error_msg = 'Invalid username or password'

    return render(request, 'login.html', {'error': error_msg})

def register_view(request):
    error_msg = None
    if request.method == 'POST':
        full_name = request.POST.get('fullname')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm = request.POST.get('confirm')

        if password != confirm:
            error_msg = 'Passwords do not match.'
        elif User.objects.filter(username=email).exists() or User.objects.filter(email=email).exists():
            error_msg = 'User with this email already exists.'
        else:
            user = User.objects.create_user(username=email, email=email, password=password)
            user.first_name = full_name
            user.save()
            return redirect('login')

    return render(request, 'register.html', {'error': error_msg})

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

def logout_view(request):
    logout(request)
    return redirect('landing')

@login_required
def weather_view(request):
    return render(request, 'weather.html')
    
@csrf_exempt
@login_required
def crop_recommend_view(request):
    if request.method == 'POST':
        try:
            # Parse JSON body
            data = json.loads(request.body)
            land_size = data.get('land_size')
            soil_type = data.get('soil_type')
            location = data.get('location')

            if not all([land_size, soil_type, location]):
                 return JsonResponse({'error': 'Missing required fields.'}, status=400)

            # Configure Gemini API
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                return JsonResponse({'error': 'Gemini API key is not configured.'}, status=500)
                
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            user_lang = request.session.get('language', 'English')
            
            prompt = f"""
            Act as a professional agricultural expert.
            Based on the following inputs, provide crop recommendations.
            IMPORTANT: Provide all output details, explanations, and advice entirely in {user_lang}.

            Inputs:
            - Land Size / Area: {land_size}
            - Soil Type: {soil_type}
            - Location: {location}

            Provide the output STRICTLY in JSON format with the following keys exactly:
            {{
                "recommended_crops": "List of suitable crops based on soil type and location.",
                "cultivation_guidance": "Basic steps for cultivating the recommended crop and suitable climate conditions.",
                "additional_suggestions": "General tips for improving crop yield and useful agricultural advice."
            }}
            Do not include any markdown formatting like ```json or anything else outside the JSON object.
            """
            
            response = model.generate_content(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            response_text = response_text.strip()
                
            # Parse JSON response
            analysis_data = json.loads(response_text)
            
            return JsonResponse({'success': True, 'data': analysis_data})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return render(request, 'crop_recommend.html')
    
@csrf_exempt
@login_required
def fertilizer_view(request):
    if request.method == 'POST':
        try:
            # Parse JSON body
            data = json.loads(request.body)
            crop_name = data.get('crop_name')
            land_details = data.get('land_details')
            crop_age = data.get('crop_age')

            if not all([crop_name, land_details, crop_age]):
                 return JsonResponse({'error': 'Missing required fields.'}, status=400)

            # Configure Gemini API
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                return JsonResponse({'error': 'Gemini API key is not configured.'}, status=500)
                
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            user_lang = request.session.get('language', 'English')
            
            prompt = f"""
            Act as a professional agricultural expert.
            Based on the following inputs, provide fertilizer recommendations.
            IMPORTANT: Provide all output details, explanations, and advice entirely in {user_lang}.

            Inputs:
            - Crop Name: {crop_name}
            - Land Details: {land_details}
            - Crop Age: {crop_age}

            Provide the output STRICTLY in JSON format with the following keys exactly:
            {{
                "recommended_fertilizer": "Name of the suitable fertilizer for the given crop.",
                "fertilizer_level": "Suggested quantity or dosage level.",
                "usage_guidance": "Basic instructions on how to apply and frequency of application."
            }}
            Do not include any markdown formatting like ```json or anything else outside the JSON object.
            """
            
            response = model.generate_content(prompt)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            response_text = response_text.strip()
                
            # Parse JSON response
            analysis_data = json.loads(response_text)
            
            return JsonResponse({'success': True, 'data': analysis_data})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return render(request, 'fertilizer.html')

@login_required
def disease_view(request):
    # Using existing template
    return render(request, 'disease.html')

@csrf_exempt
@login_required
def analyze_leaf(request):
    if request.method == 'POST' and request.FILES.get('image'):
        image_file = request.FILES['image']
        
        try:
            # Open the image using Pillow
            img = Image.open(image_file)
            
            # Configure Gemini API
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                return JsonResponse({'error': 'Gemini API key is not configured.'}, status=500)
                
            genai.configure(api_key=api_key)
            
            # Initialize the model (using gemini-2.5-flash as requested)
            model = genai.GenerativeModel('gemini-2.5-flash')
            
            user_lang = request.session.get('language', 'English')
            
            prompt = """
            Act as a professional agricultural expert specializing in plant disease diagnosis.
            IMPORTANT: Provide all output details, explanations, and advice entirely in {user_lang}.

            Carefully examine the uploaded plant leaf image and provide a precise diagnosis.

            Requirements:
            - Identify the crop type.
            - Identify the exact disease name.
            - Explain the symptoms visible in the leaf.
            - Mention the cause of the disease (fungal, bacterial, viral, pest-related, or nutrient deficiency).
            - Recommend suitable pesticide or treatment commonly used for this disease.
            - Provide dosage or application method.
            - Suggest preventive measures for future protection.

            Provide the output STRICTLY in JSON format with the following keys exactly:
            {
                "crop_name": "...",
                "disease_name": "...",
                "symptoms": "...",
                "cause": "...",
                "recommended_pesticide": "...",
                "application_method": "...",
                "prevention_tips": "..."
            }
            Do not include any markdown formatting like ```json or anything else outside the JSON object.
            """
            
            response = model.generate_content([prompt, img])
            
            # Clean up the response text in case it contains markdown
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            response_text = response_text.strip()
                
            # Parse the JSON response
            analysis_data = json.loads(response_text)
            
            return JsonResponse({'success': True, 'data': analysis_data})
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
            
    return JsonResponse({'error': 'Invalid request or no image provided.'}, status=400)
