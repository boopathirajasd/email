"""100 mark assessment: 5 sections x 10 questions x 2 marks."""

MCQ = [  # (question, options, correct option number from 0, explanation)
    ('Which language runs natively in a web browser?', ['Java', 'Python', 'JavaScript', 'C#'], 2, 'Browsers run JavaScript.'),
    ('Which data structure works as Last In, First Out?', ['Queue', 'Stack', 'Array', 'Tree'], 1, 'A stack is LIFO.'),
    ('Which SQL command changes existing rows?', ['UPDATE', 'ALTER', 'INSERT', 'CREATE'], 0, 'UPDATE changes rows; ALTER changes the table design.'),
    ('Which HTML tag creates the largest heading?', ['<h6>', '<head>', '<h1>', '<title>'], 2, '<h1> is the top heading.'),
    ('Which HTTP status code means "Not Found"?', ['200', '301', '500', '404'], 3, '404 Not Found.'),
    ('Which Git command downloads a repository for the first time?', ['git pull', 'git clone', 'git push', 'git init'], 1, 'git clone copies a repository.'),
    ('What is the time complexity of binary search?', ['O(n)', 'O(log n)', 'O(n log n)', 'O(1)'], 1, 'Each step halves the search range.'),
    ('Which CSS property controls the space inside an element border?', ['margin', 'spacing', 'padding', 'gap'], 2, 'padding is inside the border.'),
    ('Which OOP idea hides internal data behind methods?', ['Encapsulation', 'Inheritance', 'Polymorphism', 'Recursion'], 0, 'Encapsulation.'),
    ('Which of these is a NoSQL database?', ['MySQL', 'PostgreSQL', 'Oracle', 'MongoDB'], 3, 'MongoDB stores documents.'),
]

MULTI = [  # (question, options, TWO correct option numbers, explanation)
    ('Select TWO Python data types that are mutable.', ['list', 'tuple', 'dict', 'str'], [0, 2], 'list and dict can be changed.'),
    ('Select TWO relational database systems.', ['MySQL', 'MongoDB', 'PostgreSQL', 'Redis'], [0, 2], 'MySQL and PostgreSQL use tables and SQL.'),
    ('Select TWO JavaScript keywords that declare block-scoped variables.', ['var', 'let', 'const', 'def'], [1, 2], 'let and const are block scoped.'),
    ('Select TWO Java primitive types.', ['int', 'String', 'boolean', 'Integer'], [0, 2], 'String and Integer are classes.'),
    ('Select TWO HTTP methods.', ['GET', 'SEND', 'DELETE', 'FETCH'], [0, 2], 'GET and DELETE are HTTP methods.'),
    ('Select TWO pillars of object oriented programming.', ['Inheritance', 'Compilation', 'Polymorphism', 'Indentation'], [0, 2], 'Inheritance and polymorphism.'),
    ('Select TWO tools used for automated testing.', ['Selenium', 'Photoshop', 'JUnit', 'Excel'], [0, 2], 'Selenium and JUnit.'),
    ('Select TWO Django features.', ['ORM', 'JSX', 'Admin site', 'Virtual DOM'], [0, 2], 'JSX and Virtual DOM belong to React.'),
    ('Select TWO SQL aggregate functions.', ['SUM', 'WHERE', 'AVG', 'ORDER'], [0, 2], 'SUM and AVG.'),
    ('Select TWO valid Git commands.', ['git commit', 'git upload', 'git merge', 'git save'], [0, 2], 'commit and merge.'),
]

SHORT = [  # (question, accepted answers, explanation) -- capital letters and extra spaces are ignored
    ('Which keyword is used to define a function in Python?', ['def'], 'def.'),
    ('Which SQL clause is used to filter rows?', ['where', 'where clause'], 'WHERE.'),
    ('What is the full form of CSS?', ['cascading style sheets', 'cascading style sheet'], 'Cascading Style Sheets.'),
    ('Which keyword is used in Java to create an object?', ['new'], 'new.'),
    ('Which Git command uploads local commits to the remote repository?', ['git push', 'push'], 'git push.'),
    ('Which symbol starts a single line comment in Python?', ['#', 'hash'], '#.'),
    ('What is the index of the first element of an array in C?', ['0', 'zero'], 'Indexing starts at 0.'),
    ('What is the full form of API?', ['application programming interface'], 'Application Programming Interface.'),
    ('Which function prints formatted output in C?', ['printf', 'printf()'], 'printf().'),
    ('Which HTML tag is used to create a hyperlink? (write the tag name)', ['a', '<a>'], 'The <a> tag.'),
]

TRUE_FALSE = [  # (statement, True/False, explanation)
    ('Python is an interpreted language.', True, 'Python code is run by an interpreter.'),
    ('Java and JavaScript are the same language.', False, 'They are different languages.'),
    ('A primary key can contain NULL values.', False, 'A primary key is never NULL.'),
    ('HTTPS encrypts the data sent between browser and server.', True, 'HTTPS uses TLS.'),
    ('In C, a pointer stores a memory address.', True, 'That is what a pointer is.'),
    ('HTML is a programming language with loops and conditions.', False, 'HTML is a markup language.'),
    ('A queue follows First In, First Out order.', True, 'FIFO.'),
    ('A Python tuple can be modified after it is created.', False, 'Tuples are immutable.'),
    ('git commit sends your changes to GitHub.', False, 'commit is local; git push sends them.'),
    ('An interface in Java can be implemented by many classes.', True, 'Yes.'),
]

SCENARIO = [  # (scenario + question, options, correct option number from 0, explanation)
    ('A shop website shows the wrong total after a developer changed the price code yesterday.\nWhat should be done first to find the change?',
     ['Delete the project', 'Check the Git history of that code', 'Buy a bigger server', 'Change the database'], 1, 'Git history shows exactly what changed.'),
    ('A login page sends the password over plain HTTP.\nWhat is the best fix?',
     ['Use HTTPS', 'Hide the password box', 'Use a longer username', 'Change the button colour'], 0, 'HTTPS encrypts the password in transit.'),
    ('A report query on a table with 10 lakh rows searching by email is very slow.\nWhat is the best first step?',
     ['Remove the email column', 'Add an index on email', 'Restart the browser', 'Use SELECT * everywhere'], 1, 'An index speeds up lookups.'),
    ('A form accepts any text in the "Age" field and the program crashes.\nWhat should the developer add?',
     ['More colours', 'Input validation', 'A bigger font', 'Another database'], 1, 'Validate input before using it.'),
    ('Two developers edited the same line and Git reports a merge conflict.\nWhat should they do?',
     ['Delete the repository', 'Ignore the message', 'Edit the file to choose the correct code, then commit', 'Reinstall Git'], 2, 'Resolve the conflict, then commit.'),
    ('A web page looks good on a laptop but breaks on a mobile phone.\nWhat should be used?',
     ['CSS media queries', 'SQL joins', 'A compiler', 'A for loop'], 0, 'Media queries make layouts responsive.'),
    ('A user types  \' OR 1=1 --  in a login box and gets in without a password.\nWhich problem is this?',
     ['Memory leak', 'SQL injection', 'Syntax error', 'Deadlock'], 1, 'Use parameterised queries to prevent SQL injection.'),
    ('A tester must repeat the same 200 browser test cases after every release.\nWhat is the best solution?',
     ['Skip testing', 'Automate them with Selenium', 'Test only one case', 'Ask users to test'], 1, 'Automation suits repeated regression tests.'),
    ('A Django model got a new field, but the site says "no such column".\nWhat was missed?',
     ['Running makemigrations and migrate', 'Clearing the screen', 'Renaming the project', 'Adding CSS'], 0, 'Migrations update the database.'),
    ('A program runs a recursive function and fails with "stack overflow".\nWhat is the most likely reason?',
     ['The monitor is small', 'The base case is missing or never reached', 'Too many comments', 'The file name is long'], 1, 'Recursion needs a base case that is reached.'),
]
