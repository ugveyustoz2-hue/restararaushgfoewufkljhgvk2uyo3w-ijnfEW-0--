from aiogram.fsm.state import State, StatesGroup

class RegistrationForm(StatesGroup):
    first_name  = State()   # First Name input
    last_name   = State()   # Last Name input (optional)
    phone       = State()   # Phone Number input or Share contact

class AddContactForm(StatesGroup):
    first_name  = State()   # First Name
    last_name   = State()   # Last Name (optional)
    phone       = State()   # Phone Number
    email       = State()   # Email (optional)
    note        = State()   # Note (optional)
    group       = State()   # Select or input group name

class EditContactForm(StatesGroup):
    choose_field = State()  # Choose which field to edit
    new_value    = State()  # Enter the new value

class BroadcastForm(StatesGroup):
    message      = State()  # Message content
    confirm      = State()  # Yes/No confirmation

class SearchForm(StatesGroup):
    query        = State()  # Name or Phone search query

class GroupForm(StatesGroup):
    name         = State()  # Group Name
    description  = State()  # Group Description

class ReminderForm(StatesGroup):
    date_time    = State()  # DateTime target (e.g. YYYY-MM-DD HH:MM)
    message      = State()  # Reminder message contents
