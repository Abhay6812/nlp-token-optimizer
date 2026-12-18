
import httpx

API_URL = "http://127.0.0.1:8000/api/optimize"

prompts = [
    "Could you please explain to me in a very detailed and thorough way what machine learning is, using lots of beginner-friendly examples if possible?",

    "Explain how gradient descent works in machine learning. Describe the role of the learning rate, loss function, gradients, and weight updates. Include one numerical example and explain every step clearly.",

    "I want you to create a Python program using pandas that reads a CSV file named students.csv, removes duplicate rows, handles missing values in the age column using the median, and saves the cleaned dataset as cleaned_students.csv. Include comments and explain how to run the program.",

    "Create a 7-day study timetable for Python. Each day must include exactly 2 hours of study, 30 minutes of revision, and 15 minutes of practice. Do not schedule anything after 9 PM. Use a table.",

    "What is the capital of Japan?",

    "I am preparing a professional email to a software company requesting an internship opportunity in artificial intelligence and machine learning. Mention my knowledge of Python, pandas, NumPy, scikit-learn, and basic React development. Keep the tone professional, confident, and polite. Do not invent work experience or certifications. Keep the email under 180 words.",

    "Analyze sales data for Product ID PRD-2048 from January 2025 to June 2025. The monthly sales targets are 120, 135, 150, 145, 170, and 190 units. Calculate total sales, average monthly sales, and percentage growth from January to June. Do not change any numbers.",

    "Write a Python script that validates user registration input. Check email format, password length of at least 12 characters, and required fields. Never print passwords, never store plaintext passwords, and never expose personal information in error messages. Explain the security measures."
]

def main():
    with httpx.Client(timeout=90.0) as client:
        for index, prompt in enumerate(prompts, start=1):
            print("\n" + "=" * 65)
            print(f"TEST CASE {index}")
            print("=" * 65)

            try:
                response = client.post(API_URL, json={"prompt": prompt})
                response.raise_for_status()
                result = response.json()

                print("Original tokens:  ", result["original_tokens"])
                print("Optimized tokens: ", result["optimized_tokens"])
                print("Tokens saved:     ", result["tokens_saved"])
                print("Reduction:        ", result["reduction_percent"], "%")
                print("Status:           ", result["status"])
                print("Method:           ", result["optimization_method"])
                print("Reason:            ", result["reason"])
                print("\nOptimized prompt:")
                print(result["optimized_prompt"])

            except Exception as error:
                print("TEST FAILED:", str(error))


if __name__ == "__main__":
    main()
