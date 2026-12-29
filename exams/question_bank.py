"""Programming-language question bank (9 languages x 10 questions = 18 marks each).

MCQ  : (text, options, correct option number starting at 0, explanation)
FILL : (text, accepted words, explanation)
CODE : (text, sample solution, explanation, rubric)   -- 5 marks each
RUBRIC item : (label, marks, pattern, pattern, ...)    -- all patterns must be found
"""


def R(*items):  # Build a rubric list from short tuples
    return [{'label': i[0], 'marks': i[1], 'patterns': list(i[2:])} for i in items]


BANK = {
'Python': {
 'MCQ': [
  ('Which keyword defines a function in Python?', ['function', 'def', 'fun', 'define'], 1, 'def defines a function.'),
  ('Which data type is immutable?', ['list', 'dict', 'tuple', 'set'], 2, 'A tuple cannot be changed after creation.'),
  ('What is the output of print(10 // 3)?', ['3.33', '3', '4', '1'], 1, '// is floor division.'),
  ('Which function returns the number of items in a list?', ['size()', 'count()', 'len()', 'length()'], 2, 'len() gives the length.'),
  ('Which block handles an exception?', ['catch', 'except', 'error', 'rescue'], 1, 'Python uses try / except.')],
 'FILL': [
  ('A ______ loop repeats while its condition is true.', ['while'], 'while loop.'),
  ('The ______ keyword sends a value back from a function.', ['return'], 'return gives the result.'),
  ('A class constructor method is named ______.', ['__init__'], '__init__ runs when an object is created.')],
 'CODE': [
  ('Write a Python program to check whether a number entered by the user is even or odd.',
   'n = int(input("Enter a number: "))\nif n % 2 == 0:\n    print("Even")\nelse:\n    print("Odd")', 'Use n % 2.',
   R(('Reads a number from the user', 1, r'int\s*\(\s*input\s*\('), ('Checks remainder with % 2', 2, r'%\s*2\b'),
     ('Uses if and else', 1, r'\bif\b', r'\belse\b'), ('Prints Even and Odd', 1, r'print\s*\(', r'(?i)\beven\b', r'(?i)\bodd\b'))),
  ('Write a Python function factorial(n) that returns the factorial of n using a loop or recursion.',
   'def factorial(n):\n    result = 1\n    for i in range(2, n + 1):\n        result *= i\n    return result\n\nprint(factorial(5))', 'Multiply 1 to n.',
   R(('Defines factorial(n)', 1, r'def\s+factorial\s*\(\s*\w+'), ('Loop or recursive call', 2, r'\bfor\b|\bwhile\b|(?<!def )\bfactorial\s*\(\s*\w+\s*-\s*1'),
     ('Multiplies the values', 1, r'\*'), ('Returns the result', 1, r'\breturn\b')))]},
'Java': {
 'MCQ': [
  ('Which method is the entry point of a Java program?', ['start()', 'main()', 'run()', 'init()'], 1, 'Execution starts at main().'),
  ('Which keyword is used to inherit a class?', ['implements', 'inherits', 'extends', 'super'], 2, 'extends is used for class inheritance.'),
  ('Which of these is NOT a primitive type?', ['int', 'char', 'String', 'boolean'], 2, 'String is a class.'),
  ('Which collection does not allow duplicate elements?', ['ArrayList', 'LinkedList', 'HashSet', 'Vector'], 2, 'A Set holds unique elements.'),
  ('What does JVM stand for?', ['Java Virtual Machine', 'Java Variable Method', 'Joint Virtual Memory', 'Java Verified Module'], 0, 'JVM runs bytecode.')],
 'FILL': [
  ('The ______ keyword creates a new object.', ['new'], 'new allocates an object.'),
  ('A class can implement an ______, which lists abstract methods.', ['interface'], 'interface.'),
  ('The ______ block always runs after try/catch.', ['finally'], 'finally always runs.')],
 'CODE': [
  ('Write a Java program that prints the numbers 1 to 10 using a for loop.',
   'public class Main {\n    public static void main(String[] args) {\n        for (int i = 1; i <= 10; i++) {\n            System.out.println(i);\n        }\n    }\n}', 'Loop from 1 to 10.',
   R(('Declares a class', 1, r'\bclass\s+\w+'), ('Has a main method', 1, r'static\s+void\s+main\s*\('),
     ('for loop from 1 to 10', 2, r'for\s*\(\s*(int\s+)?\w+\s*=\s*1\s*;\s*\w+\s*(<=\s*10|<\s*11)\s*;'), ('Prints the value', 1, r'System\.out\.print'))),
  ('Write a Java program that finds and prints the largest number in an int array.',
   'public class Main {\n    public static void main(String[] args) {\n        int[] a = {4, 9, 2, 7};\n        int max = a[0];\n        for (int x : a) {\n            if (x > max) max = x;\n        }\n        System.out.println(max);\n    }\n}', 'Compare every element with max.',
   R(('Declares an int array', 1, r'int\s*\[\s*\]\s*\w+|int\s+\w+\s*\[\s*\]'), ('Loops through the array', 1, r'\bfor\b|\bwhile\b|\.stream\s*\('),
     ('Compares to find the largest', 2, r'if\s*\([^)]*[<>]|Math\.max\s*\(|\.max\s*\('), ('Prints the result', 1, r'System\.out\.print')))]},
'C': {
 'MCQ': [
  ('Which header file is needed for printf()?', ['stdlib.h', 'stdio.h', 'string.h', 'math.h'], 1, 'printf is declared in stdio.h.'),
  ('Which format specifier prints an int?', ['%f', '%c', '%d', '%s'], 2, '%d is for integers.'),
  ('Array indexing in C starts from', ['1', '0', '-1', 'any number'], 1, 'The first element is index 0.'),
  ('Which operator gives the address of a variable?', ['*', '&', '->', '%'], 1, '& is the address-of operator.'),
  ('Which function allocates memory at run time?', ['alloc()', 'new()', 'malloc()', 'create()'], 2, 'malloc() allocates heap memory.')],
 'FILL': [
  ('A variable that stores an address is called a ______.', ['pointer'], 'pointer.'),
  ('The ______ statement immediately exits a loop.', ['break'], 'break.'),
  ('A user-defined type that groups different variables is declared with ______.', ['struct'], 'struct.')],
 'CODE': [
  ('Write a C program to read 5 integers into an array and display all the elements using a loop.',
   '#include <stdio.h>\nint main() {\n    int a[5], i;\n    for (i = 0; i < 5; i++) scanf("%d", &a[i]);\n    for (i = 0; i < 5; i++) printf("%d ", a[i]);\n    return 0;\n}', 'Read in one loop, print in another.',
   R(('Includes stdio.h and main()', 1, r'#\s*include\s*<stdio\.h>', r'\bmain\s*\('), ('Declares an array of 5 integers', 1, r'int\b[^;]*\w+\s*\[\s*\w+\s*\]'),
     ('Reads values with scanf in a loop', 2, r'\bfor\b|\bwhile\b', r'scanf\s*\('), ('Prints the elements', 1, r'printf\s*\([^;]*\w+\s*\['))),
  ('Write a C program to find the sum of the first N natural numbers.',
   '#include <stdio.h>\nint main() {\n    int n, i, sum = 0;\n    scanf("%d", &n);\n    for (i = 1; i <= n; i++) sum += i;\n    printf("%d", sum);\n    return 0;\n}', 'Add 1 to N, or use n*(n+1)/2.',
   R(('Has main()', 1, r'\bmain\s*\('), ('Reads N', 1, r'scanf\s*\('), ('Adds the numbers (loop or formula)', 2, r'\+=|(\w+)\s*=\s*\1\s*\+|\*\s*\(\s*\w+\s*\+\s*1\s*\)\s*/\s*2'),
     ('Prints the sum', 1, r'printf\s*\(')))]},
'C++': {
 'MCQ': [
  ('Which object prints output in C++?', ['cin', 'cout', 'print', 'out'], 1, 'cout writes to the screen.'),
  ('Which feature lets a class reuse another class?', ['Encapsulation', 'Inheritance', 'Overloading', 'Casting'], 1, 'Inheritance.'),
  ('Which operator releases memory created with new?', ['free', 'remove', 'delete', 'clear'], 2, 'delete frees it.'),
  ('A constructor has the same name as the', ['file', 'object', 'class', 'namespace'], 2, 'Constructor name = class name.'),
  ('Which STL container is a dynamic array?', ['map', 'vector', 'set', 'queue'], 1, 'vector grows as needed.')],
 'FILL': [
  ('Members declared ______ cannot be accessed from outside the class.', ['private'], 'private.'),
  ('To use cout without std:: we write "using namespace ______;".', ['std'], 'std.'),
  ('A function with the same name but different parameters is called function ______.', ['overloading'], 'Overloading.')],
 'CODE': [
  ('Write a C++ program to swap two numbers and print them.',
   '#include <iostream>\nusing namespace std;\nint main() {\n    int a, b;\n    cin >> a >> b;\n    int t = a;\n    a = b;\n    b = t;\n    cout << a << " " << b;\n    return 0;\n}', 'Use a temporary variable or std::swap.',
   R(('Includes iostream and main()', 1, r'#\s*include\s*<iostream>', r'\bmain\s*\('), ('Declares two numbers', 1, r'\b(int|long|float|double)\s+\w+'),
     ('Swaps the values', 2, r'\bswap\s*\(|(\w+)\s*=\s*(\w+)\s*;\s*\2\s*=\s*(\w+)\s*;\s*\3\s*=\s*\1\b|(\w+)\s*=\s*\4\s*\+\s*\w+|\^='), ('Prints with cout', 1, r'cout\s*<<'))),
  ('Write a C++ class Rectangle with length and width, and a method that returns its area. Create an object and print the area.',
   '#include <iostream>\nusing namespace std;\nclass Rectangle {\npublic:\n    int length, width;\n    int area() { return length * width; }\n};\nint main() {\n    Rectangle r;\n    r.length = 5;\n    r.width = 3;\n    cout << r.area();\n    return 0;\n}', 'area = length * width.',
   R(('Defines class Rectangle', 1, r'class\s+Rectangle'), ('Method returns length x width', 2, r'return[^;]*\*'),
     ('Creates an object', 1, r'Rectangle\s+\w+\s*[;({=]|new\s+Rectangle'), ('Prints the area', 1, r'cout\s*<<')))]},
'C#': {
 'MCQ': [
  ('Which method prints a line in a C# console program?', ['print()', 'Console.WriteLine()', 'System.out.println()', 'echo()'], 1, 'Console.WriteLine().'),
  ('C# programs run on which platform?', ['JVM', '.NET', 'Node.js', 'PHP'], 1, '.NET runtime.'),
  ('Which keyword declares a class member that needs no object?', ['const only', 'static', 'public', 'void'], 1, 'static members belong to the class.'),
  ('Which loop is designed to visit every item of a collection?', ['for', 'foreach', 'while', 'do-while'], 1, 'foreach.'),
  ('Which symbol is used for class inheritance in C#?', ['extends', ':', '->', 'inherits'], 1, 'class B : A.')],
 'FILL': [
  ('The keyword used to import a namespace is ______.', ['using'], 'using.'),
  ('A method that returns nothing has the return type ______.', ['void'], 'void.'),
  ('Exceptions are handled with try and ______ blocks.', ['catch'], 'catch.')],
 'CODE': [
  ('Write a C# program that checks whether a number is positive, negative or zero.',
   'using System;\nclass Program {\n    static void Main() {\n        int n = int.Parse(Console.ReadLine());\n        if (n > 0) Console.WriteLine("Positive");\n        else if (n < 0) Console.WriteLine("Negative");\n        else Console.WriteLine("Zero");\n    }\n}', 'Use if / else if / else.',
   R(('Reads a number', 1, r'Console\.ReadLine\s*\('), ('Checks greater than 0', 1, r'>\s*0'), ('Checks less than 0', 1, r'<\s*0'),
     ('Handles zero with else', 1, r'\belse\b|==\s*0'), ('Prints the result', 1, r'Console\.Write'))),
  ('Write a C# program that prints the multiplication table of 5 (5 x 1 to 5 x 10).',
   'using System;\nclass Program {\n    static void Main() {\n        for (int i = 1; i <= 10; i++) {\n            Console.WriteLine("5 x " + i + " = " + (5 * i));\n        }\n    }\n}', 'Loop 1 to 10 and multiply by 5.',
   R(('Has a Main method', 1, r'static\s+(async\s+Task\s+|void\s+|int\s+)Main\s*\('), ('Loop from 1 to 10', 2, r'for\s*\(\s*(int|var)?\s*\w+\s*=\s*1\s*;\s*\w+\s*(<=\s*10|<\s*11)'),
     ('Multiplies by 5', 1, r'5\s*\*\s*\w+|\w+\s*\*\s*5'), ('Prints each line', 1, r'Console\.Write')))]},
'JavaScript': {
 'MCQ': [
  ('Which keyword declares a constant?', ['var', 'let', 'const', 'fixed'], 2, 'const.'),
  ('What is typeof [] ?', ['array', 'object', 'list', 'undefined'], 1, 'Arrays are objects.'),
  ('Which operator checks value AND type?', ['==', '=', '===', '!='], 2, '=== is strict equality.'),
  ('Which method adds an item to the end of an array?', ['push()', 'pop()', 'shift()', 'add()'], 0, 'push().'),
  ('Which method selects an element by its id?', ['document.query()', 'document.getElementById()', 'document.getId()', 'window.find()'], 1, 'getElementById().')],
 'FILL': [
  ('JSON.______() converts a JSON string into an object.', ['parse'], 'JSON.parse.'),
  ('An object that represents a future value of an async task is called a ______.', ['promise'], 'Promise.'),
  ('console.______() prints a message in the browser console.', ['log'], 'console.log.')],
 'CODE': [
  ('Write a JavaScript function that accepts two numbers and returns their sum.',
   'function add(a, b) {\n    return a + b;\n}\nconsole.log(add(2, 3));', 'Return a + b.',
   R(('Defines a function', 1, r'\bfunction\b|=>'), ('Takes two parameters', 1, r'\(\s*\w+\s*,\s*\w+\s*\)'),
     ('Adds the two values', 2, r'\w+\s*\+\s*\w+'), ('Returns the result', 1, r'\breturn\b|=>\s*\(?\s*\w+\s*\+'))),
  ('Write a JavaScript program that prints only the even numbers of the array [1, 2, 3, 4, 5, 6].',
   'const nums = [1, 2, 3, 4, 5, 6];\nfor (const n of nums) {\n    if (n % 2 === 0) console.log(n);\n}', 'Filter with n % 2 === 0.',
   R(('Creates the array', 1, r'\[\s*1\s*,\s*2\s*,'), ('Goes through the array', 1, r'\bfor\b|\.forEach|\.filter|\bwhile\b'),
     ('Tests for even with % 2', 2, r'%\s*2\b'), ('Prints with console.log', 1, r'console\.log')))]},
'SQL': {
 'MCQ': [
  ('Which command retrieves data from a table?', ['GET', 'SELECT', 'OPEN', 'SHOW DATA'], 1, 'SELECT.'),
  ('Which clause filters rows?', ['ORDER BY', 'WHERE', 'GROUP BY', 'FROM'], 1, 'WHERE.'),
  ('Which key uniquely identifies a row?', ['Foreign key', 'Primary key', 'Index key', 'Sort key'], 1, 'Primary key.'),
  ('Which function counts rows?', ['SUM()', 'TOTAL()', 'COUNT()', 'NUMBER()'], 2, 'COUNT().'),
  ('Which join returns only matching rows from both tables?', ['LEFT JOIN', 'RIGHT JOIN', 'INNER JOIN', 'FULL JOIN'], 2, 'INNER JOIN.')],
 'FILL': [
  ('The command that removes all rows but keeps the table is ______ TABLE.', ['truncate'], 'TRUNCATE TABLE.'),
  ('To sort the result we use ORDER ______.', ['by'], 'ORDER BY.'),
  ('The ______ clause filters groups created by GROUP BY.', ['having'], 'HAVING.')],
 'CODE': [
  ('Table students(id, name, marks). Write a query to show name and marks of students who scored more than 60, highest first.',
   'SELECT name, marks FROM students WHERE marks > 60 ORDER BY marks DESC;', 'WHERE then ORDER BY ... DESC.',
   R(('Selects name and marks', 1, r'select\s+[\s\S]*\bname\b[\s\S]*\bfrom\b|select\s+\*\s+from', r'select[\s\S]*(\bmarks\b[\s\S]*\bfrom\b|\*\s*from)'),
     ('From the students table', 1, r'from\s+students\b'), ('WHERE marks > 60', 2, r'where[\s\S]*marks\s*>\s*60\b'), ('ORDER BY marks DESC', 1, r'order\s+by\s+marks\s+desc'))),
  ('Table employees(id, name, department, salary). Write a query to show each department with its number of employees.',
   'SELECT department, COUNT(*) FROM employees GROUP BY department;', 'Use COUNT with GROUP BY.',
   R(('Selects the department', 1, r'select[\s\S]*\bdepartment\b[\s\S]*\bfrom\b'), ('Uses COUNT()', 2, r'count\s*\('),
     ('From the employees table', 1, r'from\s+employees\b'), ('GROUP BY department', 1, r'group\s+by\s+department')))]},
'HTML/CSS': {
 'MCQ': [
  ('What does HTML stand for?', ['Hyper Text Markup Language', 'High Transfer Machine Language', 'Hyperlink Text Management Logic', 'Home Tool Markup Language'], 0, 'HyperText Markup Language.'),
  ('Which tag creates a hyperlink?', ['<link>', '<a>', '<href>', '<url>'], 1, '<a href="...">.'),
  ('Which CSS property changes text colour?', ['font-color', 'text-color', 'color', 'foreground'], 2, 'color.'),
  ('Which selector targets an element with id "box"?', ['.box', '#box', '*box', 'box'], 1, '# selects an id.'),
  ('Which tag makes a numbered list?', ['<ul>', '<ol>', '<li>', '<nl>'], 1, '<ol> is an ordered list.')],
 'FILL': [
  ('CSS stands for Cascading ______ Sheets.', ['style'], 'Style Sheets.'),
  ('The tag used to insert an image is <______>.', ['img', '<img>'], '<img>.'),
  ('The CSS property display: ______ creates a flexible box layout.', ['flex'], 'flex.')],
 'CODE': [
  ('Write HTML for a login form with a username box, a password box and a Login button.',
   '<form>\n  <input type="text" name="username" placeholder="Username">\n  <input type="password" name="password" placeholder="Password">\n  <button type="submit">Login</button>\n</form>', 'form, two inputs and a button.',
   R(('Uses a <form> tag', 1, r'<form\b', r'</form>'), ('Username text box', 1, r'<input\b[^>]*(type\s*=\s*.?(text|email)|name\s*=\s*.?user)'),
     ('Password box', 2, r'<input\b[^>]*type\s*=\s*.?password'), ('Login button', 1, r'<button\b|<input\b[^>]*type\s*=\s*.?submit'))),
  ('Write CSS for a class "card" with white background, 10px rounded corners, 20px padding and a box shadow.',
   '.card {\n  background: #fff;\n  border-radius: 10px;\n  padding: 20px;\n  box-shadow: 0 4px 12px rgba(0,0,0,0.2);\n}', 'Four properties.',
   R(('Selector .card', 1, r'\.card\b[^{]*\{'), ('White background', 1, r'background(-color)?\s*:\s*(white|#fff|rgb\(\s*255)'),
     ('10px rounded corners', 1, r'border-radius\s*:\s*10px'), ('20px padding', 1, r'padding\s*:\s*20px'), ('Box shadow', 1, r'box-shadow\s*:')))]},
'PHP': {
 'MCQ': [
  ('PHP variables start with', ['@', '#', '$', '&'], 2, '$name.'),
  ('Which statement prints output?', ['echo', 'printout', 'console.log', 'write'], 0, 'echo.'),
  ('Which operator joins two strings?', ['+', '.', '&', ','], 1, 'The dot operator.'),
  ('Which superglobal holds POST form data?', ['$_GET', '$_POST', '$_FORM', '$_DATA'], 1, '$_POST.'),
  ('PHP code is executed on the', ['browser', 'server', 'database', 'router'], 1, 'PHP runs on the server.')],
 'FILL': [
  ('A PHP script begins with <?______', ['php'], '<?php'),
  ('The ______ function returns the number of elements in an array.', ['count', 'count()', 'sizeof'], 'count().'),
  ('The ______ loop is made for going through arrays.', ['foreach'], 'foreach.')],
 'CODE': [
  ('Write a PHP script that prints the numbers 1 to 10 using a for loop.',
   '<?php\nfor ($i = 1; $i <= 10; $i++) {\n    echo $i . "\\n";\n}', 'Loop from 1 to 10.',
   R(('Starts with <?php', 1, r'<\?php'), ('for loop from 1 to 10', 3, r'for\s*\(\s*\$\w+\s*=\s*1\s*;\s*\$\w+\s*(<=\s*10|<\s*11)\s*;'), ('Prints the value', 1, r'\b(echo|print)\b'))),
  ('Write a PHP function that returns the square of a number and print the square of 6.',
   '<?php\nfunction square($n) {\n    return $n * $n;\n}\necho square(6);', 'Return n * n.',
   R(('Defines a function with a parameter', 1, r'function\s+\w+\s*\(\s*(int\s+|float\s+)?\$\w+'), ('Multiplies the number by itself', 2, r'(\$\w+)\s*\*\s*\1\b|(\$\w+)\s*\*\*\s*2|pow\s*\(\s*\$\w+\s*,\s*2'),
     ('Returns the value', 1, r'\breturn\b'), ('Prints the square of 6', 1, r'\b(echo|print)\b', r'\(\s*6\s*\)')))]},
}
