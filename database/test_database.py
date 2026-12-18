
from database.db import get_department_by_category

department = get_department_by_category("Garbage")

if department:
    print("Department:", department["name"])
    print("Email:", department["email"])
else:
    print("Department not found!")
