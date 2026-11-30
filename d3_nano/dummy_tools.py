
import random
import math
import re
from datetime import date, datetime

from langchain_core.tools import tool


# ============================================================
# 1. CALCULATE TIP
# ============================================================

@tool
def calculate_tip(bill_amount: float, tip_percentage: float) -> str:
    """Calculate a restaurant, service, or hospitality tip/gratuity from a bill.

    Select this tool when the user wants to determine how much tip to leave,
    calculate gratuity, add a service tip to a restaurant bill, or work out
    the tipped amount based on a bill and tip percentage.

    Trigger phrases: calculate tip, gratuity, tip the waiter, restaurant tip,
    how much should I tip, add a tip, service tip.

    Inputs: bill amount and tip percentage.

    Boundaries: Do not use for general percentage calculations, discounts,
    percentage increases, or investment interest unless the user specifically
    asks for a tip.

    Examples: calculate a 15% tip on $80; how much tip should I leave on 2500?
    """
    tip = bill_amount * tip_percentage / 100
    total = bill_amount + tip
    return f"Tip: {tip:.2f}, Total bill: {total:.2f}"


# ============================================================
# 2. CONVERT TEMPERATURE
# ============================================================

@tool
def convert_temperature(value: float, from_unit: str, to_unit: str) -> str:
    """Convert temperature between Celsius, Fahrenheit and Kelvin.

    Select this tool when a user asks to convert temperature, degrees,
    Celsius to Fahrenheit, Fahrenheit to Celsius, Kelvin to Celsius,
    or another temperature-unit conversion.

    Trigger phrases: convert temperature, degrees, Celsius, Fahrenheit,
    Kelvin, how hot, temperature conversion.

    Inputs: numerical temperature, source unit and destination unit.

    Boundaries: Do not use for converting distance, weight, time, or
    percentages. Temperature must be the subject of the conversion.

    Examples: convert 30 Celsius to Fahrenheit; 100 F to C.
    """
    units = {"c": "C", "celsius": "C",
             "f": "F", "fahrenheit": "F",
             "k": "K", "kelvin": "K"}

    from_unit = units.get(from_unit.lower())
    to_unit = units.get(to_unit.lower())

    if not from_unit or not to_unit:
        return "Unsupported temperature unit."

    if from_unit == "C":
        celsius = value
    elif from_unit == "F":
        celsius = (value - 32) * 5 / 9
    else:
        celsius = value - 273.15

    if to_unit == "C":
        result = celsius
    elif to_unit == "F":
        result = (celsius * 9 / 5) + 32
    else:
        result = celsius + 273.15

    return f"{value} {from_unit} = {result:.2f} {to_unit}"


# ============================================================
# 3. CONVERT DISTANCE
# ============================================================

@tool
def convert_distance(value: float, from_unit: str, to_unit: str) -> str:
    """Convert length, distance, or linear measurement units.

    Select this tool for conversions between kilometers, meters, centimeters,
    millimeters, miles, feet, inches and yards.

    Trigger phrases: convert distance, convert length, km to miles,
    miles to kilometers, meters to feet, inches to centimeters,
    how far, distance conversion.

    Inputs: numeric distance, source unit and destination unit.

    Boundaries: Do not select for mass, weight, temperature, area,
    or unrelated numerical calculations.

    Examples: convert 100 kilometers to miles; 5 feet to meters.
    """
    units = {
        "km": 1000, "kilometer": 1000, "kilometers": 1000,
        "m": 1, "meter": 1, "meters": 1,
        "cm": 0.01, "centimeter": 0.01, "centimeters": 0.01,
        "mm": 0.001, "millimeter": 0.001, "millimeters": 0.001,
        "mile": 1609.344, "miles": 1609.344,
        "mi": 1609.344,
        "ft": 0.3048, "foot": 0.3048, "feet": 0.3048,
        "in": 0.0254, "inch": 0.0254, "inches": 0.0254,
        "yard": 0.9144, "yards": 0.9144, "yd": 0.9144
    }

    a = units.get(from_unit.lower())
    b = units.get(to_unit.lower())

    if a is None or b is None:
        return "Unsupported distance unit."

    result = value * a / b
    return f"{value} {from_unit} = {result:.4f} {to_unit}"


# ============================================================
# 4. CONVERT WEIGHT
# ============================================================

@tool
def convert_weight(value: float, from_unit: str, to_unit: str) -> str:
    """Convert weight or mass between kilograms, grams, pounds and ounces.

    Select this tool for weight and mass conversions, including kg to pounds,
    pounds to kilograms, grams to ounces, or ounces to grams.

    Trigger phrases: convert weight, convert mass, kg to lbs, pounds to kg,
    kilograms to pounds, grams to ounces, how much does it weigh.

    Inputs: numeric weight/mass, source unit and destination unit.

    Boundaries: Do not use for distance, temperature, BMI calculations,
    or area. BMI is calculated by the BMI tool; this tool only converts weight.

    Examples: convert 70 kg to pounds; 10 pounds in kilograms.
    """
    units = {
        "kg": 1, "kilogram": 1, "kilograms": 1,
        "g": 0.001, "gram": 0.001, "grams": 0.001,
        "lb": 0.45359237, "lbs": 0.45359237,
        "pound": 0.45359237, "pounds": 0.45359237,
        "oz": 0.028349523125, "ounce": 0.028349523125,
        "ounces": 0.028349523125
    }

    a = units.get(from_unit.lower())
    b = units.get(to_unit.lower())

    if a is None or b is None:
        return "Unsupported weight unit."

    result = value * a / b
    return f"{value} {from_unit} = {result:.4f} {to_unit}"


# ============================================================
# 5. CALCULATE PERCENTAGE
# ============================================================

@tool
def calculate_percentage(value: float, percentage: float) -> str:
    """Calculate a percentage of a numerical value.

    Select this tool when a user asks what a percentage of a number is,
    calculates a percentage amount, determines a percentage-based value,
    or asks questions such as what is 15 percent of 2500.

    Trigger phrases: calculate percentage, percent of, percentage of,
    find 15 percent, calculate percent, percentage amount.

    Inputs: base numerical value and requested percentage.

    Boundaries: Do not select for compound interest, gratuity, or a specific
    domain calculation when a specialized tool is a better match.
    For general percentage arithmetic, this is the appropriate tool.

    Examples: calculate 15% of 2500; what is 20 percent of 500?
    """
    result = value * percentage / 100
    return f"{percentage}% of {value} = {result:.2f}"


# ============================================================
# 6. CALCULATE COMPOUND INTEREST
# ============================================================

@tool
def calculate_compound_interest(
    principal: float,
    rate: float,
    years: float,
    frequency: int = 1
) -> str:
    """Calculate compound interest, investment growth, or accumulated savings.

    Select this tool when a user wants to calculate the future value of money
    that earns interest over time, compounded periodically. This includes
    investment growth, savings growth, accumulated balance, compound returns,
    or interest earned on an investment or deposit.

    Trigger phrases: compound interest, investment growth, compounded annually,
    future value, accumulated savings, how much will my money grow,
    final investment balance, interest earned over time, compound returns.

    Inputs: principal amount, annual interest rate, investment duration
    in years, and compounding frequency per year.

    Boundaries: Do not use for a one-time percentage calculation,
    restaurant tips, simple percentage arithmetic, or a simple discount.
    A percentage of a number alone belongs to calculate_percentage.

    Examples: calculate compound interest on 10000 at 5% for 10 years;
    how much will 5000 grow to with annual compounding?
    """
    amount = principal * (1 + rate / (100 * frequency)) ** (frequency * years)
    interest = amount - principal

    return (
        f"Future value: {amount:.2f}, "
        f"Compound interest earned: {interest:.2f}"
    )


# ============================================================
# 7. CALCULATE AGE
# ============================================================

@tool
def calculate_age(birth_date: str) -> str:
    """Calculate a person's current age using their date of birth.

    Select this tool when the user asks how old someone is, wants to
    calculate age, determine years since birth, or calculate age
    from a birth date.

    Trigger phrases: calculate age, how old am I, age from date of birth,
    years old, current age, age calculator.

    Inputs: date of birth in YYYY-MM-DD format.

    Boundaries: Do not use for general date differences between two dates,
    weekday identification, or date formatting.

    Examples: calculate my age if I was born on 2000-01-15;
    how old is someone born on 1995-05-20?
    """
    dob = datetime.strptime(birth_date, "%Y-%m-%d").date()
    today = date.today()

    age = today.year - dob.year
    if (today.month, today.day) < (dob.month, dob.day):
        age -= 1

    return f"Age: {age} years"


# ============================================================
# 8. COUNT WORDS
# ============================================================

@tool
def count_words(text: str) -> str:
    """Count the number of words in text, a sentence, paragraph, or document excerpt.

    Select this tool when a user wants a word count, the number of words,
    text length in words, or to count words in supplied text.

    Trigger phrases: count words, word count, how many words,
    number of words in this text, count the words.

    Inputs: text or a sentence provided by the user.

    Boundaries: Do not select for language identification, keyword extraction,
    sentiment analysis, translation, or summarization unless word counting
    is explicitly requested.

    Examples: count words in this sentence; how many words are in this paragraph?
    """
    words = re.findall(r"\b[\w'-]+\b", text)
    return f"Word count: {len(words)}"


# ============================================================
# 9. DETECT LANGUAGE
# ============================================================

@tool
def detect_language(text: str) -> str:
    """Identify or recognize the language of supplied text.

    Select this tool when a user asks which language a text is written in,
    wants language identification, language recognition, or asks to
    determine the language of a sentence, paragraph or message.

    Trigger phrases: detect language, identify language, what language is this,
    recognize the language, determine which language, language identification.

    Inputs: text, sentence, paragraph or message.

    Boundaries: Do not use for translation, word counting, sentiment analysis,
    keyword extraction, or summarization. This tool identifies language only.

    Examples: identify the language of Bonjour; what language is this text?
    """
    lowered = text.lower()

    if any(c in text for c in "你好您好嗎我你他們這是嗎"):
        language = "Chinese"
    elif any(c in text for c in "مرحباالسلامالعربية"):
        language = "Arabic"
    elif any(c in text for c in "अआइईउऊ"):
        language = "Hindi"
    elif any(c in text for c in "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"):
        language = "Arabic"
    elif any(c in text for c in "ñ¿áéíóú"):
        language = "Spanish"
    elif "bonjour" in lowered or "merci" in lowered:
        language = "French"
    elif "hallo" in lowered or "danke" in lowered:
        language = "German"
    else:
        language = "English (heuristic)"

    return f"Detected language: {language}"


# ============================================================
# 10. TRANSLATE TEXT
# ============================================================

@tool
def translate_text(text: str, target_language: str) -> str:
    """Translate text or a sentence into a specified target language.

    Select this tool when a user wants a translation, asks to translate words,
    phrases, messages, sentences or paragraphs, or convert text from one
    language to another linguistically.

    Trigger phrases: translate, translation, translate into, translate to,
    convert this text into another language, say this in Spanish,
    translate this sentence.

    Inputs: source text and the requested target language.

    Boundaries: Do not select for language identification, word counting,
    sentiment analysis, summarization or keyword extraction.
    This mock tool does not perform actual machine translation.

    Examples: translate hello into French; translate this paragraph to Urdu.
    """
    return (
        f"Translation requested into {target_language}. "
        f"Mock translation tool received text: {text}"
    )


# ============================================================
# 11. SENTIMENT ANALYSIS
# ============================================================

@tool
def sentiment_analysis(text: str) -> str:
    """Analyze the emotional tone, opinion, or sentiment of supplied text.

    Select this tool when the user wants to determine whether text is positive,
    negative or neutral, analyze opinions, identify emotional tone,
    evaluate customer feedback, or classify sentiment.

    Trigger phrases: sentiment analysis, analyze sentiment, positive or negative,
    emotional tone, opinion analysis, customer feedback sentiment,
    determine the mood of this text.

    Inputs: text, review, comment, feedback, sentence or message.

    Boundaries: Do not use for language detection, translation,
    word counting, summarization or keyword extraction.

    Examples: analyze sentiment of this review; is this comment positive?
    """
    positive = {"good", "great", "excellent", "happy", "love", "wonderful",
                "amazing", "best", "awesome", "positive"}
    negative = {"bad", "terrible", "hate", "poor", "worst", "awful",
                "sad", "negative", "disappointing", "horrible"}

    words = set(re.findall(r"\b\w+\b", text.lower()))

    pos = len(words & positive)
    neg = len(words & negative)

    if pos > neg:
        result = "Positive"
    elif neg > pos:
        result = "Negative"
    else:
        result = "Neutral"

    return f"Sentiment: {result} (mock rule-based analysis)"


# ============================================================
# 12. EXTRACT KEYWORDS
# ============================================================

@tool
def extract_keywords(text: str) -> str:
    """Extract important words, terms, phrases or keywords from text.

    Select this tool when the user wants key terms, important words,
    main keywords, relevant phrases, or keyword extraction from a paragraph,
    article, document excerpt or description.

    Trigger phrases: extract keywords, key terms, important words,
    main keywords, keywords from text, identify key phrases.

    Inputs: text or a document excerpt.

    Boundaries: Do not use for word counting, sentiment analysis,
    language identification or full-text summarization.
    Keywords are not the same as a complete summary.

    Examples: extract important keywords from this paragraph;
    find the main terms in this article.
    """
    stopwords = {
        "the", "a", "an", "is", "are", "was", "were", "and", "or",
        "of", "to", "in", "on", "for", "with", "this", "that", "it",
        "as", "by", "at", "from", "be", "has", "have", "had", "i",
        "you", "he", "she", "we", "they", "my", "your", "our", "their"
    }

    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    filtered = [w for w in words if w not in stopwords]

    counts = {}
    for word in filtered:
        counts[word] = counts.get(word, 0) + 1

    keywords = sorted(counts, key=counts.get, reverse=True)[:10]
    return f"Keywords: {', '.join(keywords)}"


# ============================================================
# 13. GENERATE SUMMARY
# ============================================================

@tool
def generate_summary(text: str) -> str:
    """Summarize, shorten, condense or create a concise overview of text.

    Select this tool when the user wants a summary of a paragraph, article,
    document, conversation or content, or asks for the main points,
    a shorter version, an overview or a concise explanation of supplied text.

    Trigger phrases: summarize, summary, summarise, give me an overview,
    shorten this text, main points, concise version, brief summary,
    summarize this paragraph.

    Inputs: supplied text or content.

    Boundaries: Do not use for keyword extraction alone, translation,
    sentiment analysis, word counting, or creative writing.
    This mock tool does not perform actual intelligent summarization.

    Examples: summarize this article; give me the main points of this text.
    """
    words = text.split()
    return "Mock summary: " + " ".join(words[:50])


# ============================================================
# 14. GENERATE POEM
# ============================================================

@tool
def generate_poem(topic: str) -> str:
    """Generate creative poetry, verses, rhymes or a poem about a topic.

    Select this tool when a user wants a poem, poetry, rhyming verses,
    creative lines, a short poetic piece or poetic writing about a subject.

    Trigger phrases: write a poem, poetry, compose verses, rhyme,
    poem about, poetic lines, write a short poem.

    Inputs: poem topic, subject, theme or creative prompt.

    Boundaries: Do not use for quizzes, factual explanations,
    summaries or calculations.

    Examples: write a poem about nature; create four verses about friendship.
    """
    return f"Mock poem about {topic}: \nA thought of {topic} takes flight,\nThrough dreams and words into the light."


# ============================================================
# 15. GENERATE QUIZ
# ============================================================

@tool
def generate_quiz(topic: str, number_of_questions: int = 5) -> str:
    """Generate quiz questions, test questions, practice questions or assessments.

    Select this tool when the user asks for a quiz, test, MCQs,
    practice questions, assessment, knowledge check or questions
    to test understanding of a particular subject.

    Trigger phrases: create a quiz, generate MCQs, test me, practice questions,
    make a test, quiz about, assessment questions, knowledge check.

    Inputs: topic, subject and optional number of questions.

    Boundaries: Do not use for general explanations, poems, summaries,
    calculations or simple factual answers.

    Examples: create a 10-question quiz about Python;
    generate five MCQs about machine learning.
    """
    return f"Mock quiz: {number_of_questions} questions about {topic}"


# ============================================================
# 16. EXPLAIN CONCEPT
# ============================================================

@tool
def explain_concept(concept: str) -> str:
    """Explain, teach or clarify a concept, topic, term or idea.

    Select this tool when the user wants to understand how something works,
    learn a concept, receive an explanation, understand a technical term,
    or get a simplified or beginner-friendly description of a topic.

    Trigger phrases: explain, what is, how does it work, teach me,
    help me understand, describe the concept, meaning of, clarify.

    Inputs: concept, subject, technical term, topic or idea.

    Boundaries: Do not use for quiz generation, poetry, translation,
    summarization of supplied text or numerical calculations.

    Examples: explain machine learning, what is an API, explain recursion simply.
    """
    return f"Mock explanation requested for: {concept}"


# ============================================================
# 17. VALIDATE EMAIL ADDRESS
# ============================================================

@tool
def validate_email_address(email: str) -> str:
    """Check the basic syntactic format of an email address.

    Select this tool when a user wants to validate an email,
    check if an email format is correct, verify email syntax,
    or determine whether an email string looks valid.

    Trigger phrases: validate email, check email address, is this email valid,
    verify email format, email validation, check email syntax.

    Inputs: an email address string.

    Boundaries: Do not use for generating usernames, password validation,
    or verifying whether an actual mailbox exists.
    This tool only checks basic syntax.

    Examples: validate john@example.com; check whether this email is valid.
    """
    pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
    result = bool(re.match(pattern, email))
    return f"Email format valid: {result}"


# ============================================================
# 18. GENERATE USERNAME
# ============================================================

@tool
def generate_username(name: str) -> str:
    """Generate a username, account handle or user ID from a person's name.

    Select this tool when a user wants username ideas, an online handle,
    a social-media username, a profile name, or a name-based account ID.

    Trigger phrases: generate username, username ideas, create a username,
    make a handle, social media handle, user ID from my name.

    Inputs: name, nickname, personal name or username theme.

    Boundaries: Do not use for email validation, keyword extraction,
    random-number generation or general text writing.

    Examples: generate username for Hamdan Raja;
    create a username for my Instagram account.
    """
    cleaned = re.sub(r"\s+", "", name.lower())
    return f"Suggested username: {cleaned}, {cleaned}_123, {cleaned}_official"


# ============================================================
# 19. GENERATE RANDOM NUMBER
# ============================================================

@tool
def generate_random_number(minimum: int, maximum: int) -> str:
    """Generate a random integer within a specified numeric range.

    Select this tool when a user wants a random number, a number picked
    randomly, a number between two values, a random integer,
    or a random selection of a numeric value within bounds.

    Trigger phrases: random number, generate random, pick a number,
    number between, roll a random number, random integer.

    Inputs: minimum and maximum numerical boundaries.

    Boundaries: Do not use for finding maximum or minimum values
    from an existing list, averages, percentages or deterministic calculations.

    Examples: generate a random number between 1 and 100;
    pick a random integer between 10 and 50.
    """
    return f"Random number: {random.randint(minimum, maximum)}"


# ============================================================
# 20. CALCULATE RECTANGLE AREA
# ============================================================

@tool
def calculate_rectangle_area(length: float, width: float) -> str:
    """Calculate the area of a rectangle using length and width.

    Select this tool when a user wants the area of a rectangle,
    rectangular floor, rectangular surface or a two-dimensional
    rectangular shape.

    Trigger phrases: rectangle area, area of a rectangle,
    length times width, rectangular surface area.

    Inputs: rectangle length and width.

    Boundaries: Do not use for circles, triangles, perimeter,
    distance conversions or general geometry unrelated to rectangle area.

    Examples: calculate area of a rectangle 10 by 5;
    how many square meters is a room 4 meters by 6 meters?
    """
    area = length * width
    return f"Rectangle area: {area}"


# ============================================================
# 21. CALCULATE CIRCLE AREA
# ============================================================

@tool
def calculate_circle_area(radius: float) -> str:
    """Calculate the area of a circle using its radius.

    Select this tool when a user wants circle area, the area of a circular
    surface, the area inside a circle, or a calculation using pi and radius.

    Trigger phrases: circle area, area of a circle, circular area,
    calculate pi times radius squared, area inside a circle.

    Inputs: radius of the circle.

    Boundaries: Do not use for rectangle area, triangle area,
    circumference, diameter conversion or unrelated calculations.

    Examples: calculate the area of a circle with radius 5;
    find circular area for a 10-unit radius.
    """
    area = math.pi * radius ** 2
    return f"Circle area: {area:.4f}"


# ============================================================
# 22. CALCULATE TRIANGLE AREA
# ============================================================

@tool
def calculate_triangle_area(base: float, height: float) -> str:
    """Calculate the area of a triangle using its base and perpendicular height.

    Select this tool when a user asks for triangle area, the area of a
    triangular shape, or calculates a triangular surface using base and height.

    Trigger phrases: triangle area, area of triangle,
    triangular surface, half base times height.

    Inputs: triangle base and perpendicular height.

    Boundaries: Do not use for circle area, rectangle area,
    perimeter or other geometric shapes.

    Examples: calculate area of triangle with base 10 and height 5;
    find the triangular area.
    """
    area = 0.5 * base * height
    return f"Triangle area: {area}"


# ============================================================
# 23. CHECK LEAP YEAR
# ============================================================

@tool
def check_leap_year(year: int) -> str:
    """Determine whether a given calendar year is a leap year.

    Select this tool when the user asks whether a year is a leap year,
    checks for February 29, or wants to know if a year has 366 days.

    Trigger phrases: leap year, is this a leap year,
    leap-year check, February 29, 366 days in a year.

    Inputs: a calendar year.

    Boundaries: Do not use for finding weekdays, calculating age,
    date differences or timestamp formatting.

    Examples: check whether 2024 is a leap year;
    is 2025 a leap year?
    """
    leap = (year % 400 == 0) or (year % 4 == 0 and year % 100 != 0)
    return f"{year} is {'a leap year' if leap else 'not a leap year'}"


# ============================================================
# 24. CALCULATE DATE DIFFERENCE
# ============================================================

@tool
def calculate_date_difference(start_date: str, end_date: str) -> str:
    """Calculate the number of days between two dates.

    Select this tool when a user wants the difference between dates,
    days elapsed, days remaining between two dates, the duration
    between a start date and an end date, or date interval calculations.

    Trigger phrases: date difference, days between dates,
    how many days between, duration between dates,
    days elapsed, date interval, days from one date to another.

    Inputs: start date and end date in YYYY-MM-DD format.

    Boundaries: Do not use for age calculations, weekday identification,
    date formatting or leap-year checking.

    Examples: how many days between January 1 and March 1;
    calculate the difference between 2026-01-01 and 2026-02-01.
    """
    d1 = datetime.strptime(start_date, "%Y-%m-%d").date()
    d2 = datetime.strptime(end_date, "%Y-%m-%d").date()
    return f"Date difference: {abs((d2 - d1).days)} days"


# ============================================================
# 25. FORMAT TIMESTAMP
# ============================================================

@tool
def format_timestamp(timestamp: str) -> str:
    """Format, reformat or convert a timestamp into a readable date/time string.

    Select this tool when a user wants to format a timestamp,
    make a date/time human-readable, reformat datetime strings,
    or display date and time in a particular readable style.

    Trigger phrases: format timestamp, format date time,
    readable timestamp, convert datetime format,
    display timestamp, reformat date.

    Inputs: timestamp or datetime string.

    Boundaries: Do not use for identifying weekdays,
    calculating age, or calculating the number of days between dates.

    Examples: format this timestamp; make 2026-11-26T10:30 readable.
    """
    try:
        dt = datetime.fromisoformat(timestamp)
        return f"Formatted timestamp: {dt.strftime('%B %d, %Y at %I:%M %p')}"
    except ValueError:
        return "Unable to parse timestamp."


# ============================================================
# 26. FIND WEEKDAY
# ============================================================

@tool
def find_weekday(date_string: str) -> str:
    """Determine the day of the week for a given calendar date.

    Select this tool when the user wants to know which weekday a date falls on,
    such as Monday, Tuesday, Wednesday, Thursday, Friday, Saturday or Sunday.

    Trigger phrases: weekday, day of the week, what day was,
    what day will, which weekday, weekday for a date.

    Inputs: a date in YYYY-MM-DD format.

    Boundaries: Do not use for age calculations, date differences,
    leap-year checking or timestamp formatting.

    Examples: what day is 2026-11-26; find the weekday of my birthday.
    """
    d = datetime.strptime(date_string, "%Y-%m-%d")
    return f"Weekday: {d.strftime('%A')}"


# ============================================================
# 27. CALCULATE BMI
# ============================================================

@tool
def calculate_bmi(weight_kg: float, height_m: float) -> str:
    """Calculate Body Mass Index (BMI) from weight and height.

    Select this tool when a user wants to calculate BMI,
    body mass index, a weight-to-height health metric,
    or asks for their BMI using kilograms and meters.

    Trigger phrases: calculate BMI, body mass index,
    BMI calculator, weight-to-height ratio, calculate my BMI.

    Inputs: body weight in kilograms and height in meters.

    Boundaries: Do not use for weight conversions, percentages,
    general weight calculations or area. This tool specifically
    calculates BMI using weight and height.

    Examples: calculate BMI for 70 kg and 1.75 meters;
    find my body mass index.
    """
    bmi = weight_kg / (height_m ** 2)
    return f"BMI: {bmi:.2f}"


# ============================================================
# 28. CALCULATE AVERAGE
# ============================================================

@tool
def calculate_average(numbers: list[float]) -> str:
    """Calculate the arithmetic mean or average of a list of numbers.

    Select this tool when a user wants the average, mean, average score,
    average value, typical numerical value, or sum divided by count
    for a supplied list of numbers.

    Trigger phrases: calculate average, find the mean,
    average of numbers, mean value, average score,
    arithmetic mean, calculate the average of this list.

    Inputs: list of numerical values.

    Boundaries: Do not use for maximum, minimum, random numbers,
    percentages or other specialized calculations.

    Examples: calculate the average of 10, 20 and 30;
    find the mean of these values.
    """
    if not numbers:
        return "No numbers supplied."

    return f"Average: {sum(numbers) / len(numbers):.4f}"


# ============================================================
# 29. FIND MAXIMUM VALUE
# ============================================================

@tool
def find_maximum_value(numbers: list[float]) -> str:
    """Find the maximum, largest, highest or greatest number in a list.

    Select this tool when a user wants the biggest numerical value,
    highest number, largest element, maximum value, top value
    or greatest number among multiple supplied values.

    Trigger phrases: maximum, max, largest, highest, greatest,
    biggest number, top value, find the maximum,
    highest value in this list.

    Inputs: a list or collection of numbers.

    Boundaries: Do not use for minimum, smallest, average, mean,
    random number generation or general percentage calculations.

    Examples: find the maximum of 5, 10 and 20;
    what is the largest number in this list?
    """
    if not numbers:
        return "No numbers supplied."

    return f"Maximum value: {max(numbers)}"


# ============================================================
# 30. FIND MINIMUM VALUE
# ============================================================

@tool
def find_minimum_value(numbers: list[float]) -> str:
    """Find the minimum, smallest, lowest or least number in a list.

    Select this tool when a user wants the smallest numerical value,
    lowest number, minimum element, least value or minimum
    among a supplied collection of numbers.

    Trigger phrases: minimum, min, smallest, lowest, least,
    find the minimum, lowest value, smallest number in this list.

    Inputs: a list or collection of numerical values.

    Boundaries: Do not use for maximum, largest, average, mean,
    random number generation or percentage calculations.

    Examples: find the minimum of 5, 10 and 20;
    what is the smallest value in this list?
    """
    if not numbers:
        return "No numbers supplied."

    return f"Minimum value: {min(numbers)}"


# ============================================================
# TOOL REGISTRY
# ============================================================

TOOLS = [
    calculate_tip,
    convert_temperature,
    convert_distance,
    convert_weight,
    calculate_percentage,
    calculate_compound_interest,
    calculate_age,
    count_words,
    detect_language,
    translate_text,
    sentiment_analysis,
    extract_keywords,
    generate_summary,
    generate_poem,
    generate_quiz,
    explain_concept,
    validate_email_address,
    generate_username,
    generate_random_number,
    calculate_rectangle_area,
    calculate_circle_area,
    calculate_triangle_area,
    check_leap_year,
    calculate_date_difference,
    format_timestamp,
    find_weekday,
    calculate_bmi,
    calculate_average,
    find_maximum_value,
    find_minimum_value
]


TOOL_BY_NAME = {tool.name: tool for tool in TOOLS}


# ============================================================
# CHOICE CRITERIA
# ============================================================

def get_choice_criteria():
    """Return scalar choice labels containing tool names and descriptions."""
    return [
        f"{t.name} | {t.description}"
        for t in TOOLS
    ]


# Backwards-compatible name used by the old standalone Laya selector.
get_laya_choice_criteria = get_choice_criteria


# ============================================================
# TOOL DESCRIPTIONS FOR STREAMLIT UI
# ============================================================

def get_tool_descriptions():
    """Return tool names and descriptions for display in the application."""
    return [
        {
            "name": t.name,
            "description": t.description
        }
        for t in TOOLS
    ]
