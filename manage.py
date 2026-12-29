#!/usr/bin/env python
"""Django command-line utility."""  # Module docstring
import os  # Used to set environment variables
import sys  # Used to read command-line arguments


def main():  # Entry point of manage.py
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')  # Tell Django where settings are
    from django.core.management import execute_from_command_line  # Import Django command runner
    execute_from_command_line(sys.argv)  # Run the command typed by the user


if __name__ == '__main__':  # Run only when executed directly
    main()  # Call main function
