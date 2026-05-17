import phonenumbers
from phonenumbers import geocoder
import time, random

def start_phone_tracer(target):
    print(f'PhoneTracer V2.1 - OSINT')
    print(f'Target: {target}')
    print("Initializing Trace...")
    p=phonenumbers.parse(target, None)
    r=geocoder.description_for_number(p, 'en')
    print(f'Location: {r}')
    print("Trace complete")

start_phone_tracer('+44-7300-512534')    