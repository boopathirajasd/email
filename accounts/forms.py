from django import forms  # Django form fields
from django.contrib.auth.forms import UserCreationForm  # Built-in signup form (handles passwords)
from .models import User  # Our custom user model


class StudentRegistrationForm(UserCreationForm):  # Public registration form for students
    email = forms.EmailField(  # Email field
        required=True,  # Must be filled
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter your email'})  # Look and hint
    )  # End email
    phone = forms.CharField(  # Phone field
        max_length=15,  # Maximum 15 characters
        required=True,  # Must be filled
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your phone number'})  # Look and hint
    )  # End phone
    location = forms.CharField(  # Location field
        max_length=100,  # Maximum 100 characters
        required=True,  # Must be filled
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your location'})  # Look and hint
    )  # End location
    qualification = forms.CharField(  # Qualification field
        max_length=100,  # Maximum 100 characters
        required=True,  # Must be filled
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your qualification'})  # Look and hint
    )  # End qualification

    class Meta:  # Form options
        model = User  # Save into the User table
        fields = ['first_name', 'username', 'register_number', 'email', 'phone', 'college', 'department', 'batch', 'location', 'qualification', 'password1', 'password2']  # Fields shown, in order

    def __init__(self, *args, **kwargs):  # Runs when the form is created
        super().__init__(*args, **kwargs)  # Initialise the parent form
        for field in self.fields.values():  # Loop over every field
            field.widget.attrs.update({'class': 'form-control'})  # Add CSS class to every field
        for name in ['first_name', 'register_number', 'college', 'department', 'batch']:  # Candidate details that must be filled
            self.fields[name].required = True  # Make them required
        self.fields['first_name'].label = 'Full name'  # Friendly label
        self.fields['register_number'].label = 'Register / roll number'  # Friendly label

    def clean_register_number(self):  # Check the register number
        number = self.cleaned_data['register_number'].strip().upper()  # Remove spaces, use capital letters
        if User.objects.filter(register_number__iexact=number).exists():  # Already used by another student?
            raise forms.ValidationError('This register number is already registered.')  # Show error
        return number  # Cleaned value

    def save(self, commit=True):  # Save the new student
        user = super().save(commit=False)  # Build user without saving yet
        user.email = self.cleaned_data['email']  # Copy email
        user.phone = self.cleaned_data['phone']  # Copy phone
        user.location = self.cleaned_data['location']  # Copy location
        user.qualification = self.cleaned_data['qualification']  # Copy qualification
        user.register_number = self.cleaned_data['register_number']  # Copy register number
        user.college = self.cleaned_data['college']  # Copy college
        user.department = self.cleaned_data['department']  # Copy department
        user.batch = self.cleaned_data['batch']  # Copy batch
        user.role = 'STUDENT'  # Public registration ALWAYS creates a STUDENT
        if commit:  # Save only when asked
            user.save()  # Write to database
        return user  # Return the new user


class StudentProfileForm(forms.ModelForm):  # Lets a student complete / correct the candidate details
    class Meta:  # Form options
        model = User  # Edit the User table
        fields = ['first_name', 'register_number', 'email', 'phone', 'college', 'department', 'batch', 'location', 'qualification']  # Editable fields

    def __init__(self, *args, **kwargs):  # Runs when the form is created
        super().__init__(*args, **kwargs)  # Initialise the parent form
        for field in self.fields.values():  # Loop over every field
            field.widget.attrs.update({'class': 'form-control'})  # Add CSS class
            field.required = True  # Every detail is needed for the test
        self.fields['first_name'].label = 'Full name'  # Friendly label
        self.fields['register_number'].label = 'Register / roll number'  # Friendly label

    def clean_register_number(self):  # Check the register number
        number = self.cleaned_data['register_number'].strip().upper()  # Remove spaces, use capital letters
        if User.objects.filter(register_number__iexact=number).exclude(pk=self.instance.pk).exists():  # Used by someone else?
            raise forms.ValidationError('This register number belongs to another student.')  # Show error
        return number  # Cleaned value


class TrainerAddStudentForm(StudentRegistrationForm):  # Trainer adds a student and picks tests
    tests = forms.ModelMultipleChoiceField(queryset=None, required=False, widget=forms.CheckboxSelectMultiple, label='Assign these tests')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from exams.models import ModelTest  # Imported here to avoid a circular import
        self.fields['tests'].queryset = ModelTest.objects.filter(is_published=True).order_by('test_number')
        self.fields['tests'].widget.attrs.pop('class', None)  # Checkboxes are not text boxes
        self.fields['tests'].label_from_instance = lambda t: f'{t.test_number}. {t.title}'
