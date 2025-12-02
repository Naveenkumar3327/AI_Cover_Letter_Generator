from transformers import pipeline

generator = pipeline('text-generation', model='gpt2')

def generate_letter(letter_type, data):
    prompt = f"Generate a professional {letter_type} based on the following details: {data}. Make it formal and complete."
    try:
        result = generator(prompt, max_length=500, num_return_sequences=1)
        return result[0]['generated_text']
    except Exception as e:
        return f"Error generating letter: {str(e)}. Please check the model setup."

# Generate the On-duty Letter
data = {'name': 'Naveenkumar', 'date': '11/12/2003', 'purpose': 'hackathon', 'location': 'Chennai'}
letter = generate_letter('On-duty Letter', data)
print(letter)
