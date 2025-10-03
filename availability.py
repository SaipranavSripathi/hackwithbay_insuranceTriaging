import google.generativeai as genai

genai.configure(api_key='AIzaSyBPjY1-G2DwcWmxzLOuJm7TfrXAciuvTzw')

for model in genai.list_models():
    print(model.name, model.supported_generation_methods)
