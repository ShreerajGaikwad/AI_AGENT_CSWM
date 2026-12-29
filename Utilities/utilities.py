import os

START_SEQUENCE = "\03[90m" # ANSI escape code for gray text
END_SEQUENCE = "\03[0m" # ANSI escape code to reset text color

def log(text):
    if(os.getenv("DEBUG") == "True"):
        print(f"    {START_SEQUENCE}{text}{END_SEQUENCE}")