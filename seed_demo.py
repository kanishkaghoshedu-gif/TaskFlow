from main import db
sample=[('Complete Python assignment','Revise functions and decorators','2027-01-04','High','In Progress'),('Design database schema','Create SQL tables and constraints','2027-01-05','High','Pending'),('Build REST API endpoints','Implement CRUD operations','2027-01-06','Medium','In Progress'),('Prepare project report','Write objectives and architecture','2027-01-08','Medium','Pending'),('Set up development environment','Install Python and dependencies','2027-01-02','Low','Completed'),('Create project repository','Organise the initial project files','2027-01-03','Low','Completed')]
with db() as c:
    if c.execute('SELECT COUNT(*) FROM tasks').fetchone()[0]==0:
        c.executemany('INSERT INTO tasks(title,description,due_date,priority,status) VALUES(?,?,?,?,?)',sample)
        print('Demo tasks added.')
    else: print('Database already contains tasks.')

