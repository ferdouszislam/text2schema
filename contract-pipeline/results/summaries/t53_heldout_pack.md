## 1. 67552f0a13602ec03b41a9c9

The following is a description of the business requirements for a supply chain management system database:

The system is a supply chain management system designed to integrate and manage key data related to suppliers, warehouses, employees, projects, parts, supplies, inventory, and other aspects to facilitate efficient supply chain operations. The system includes multiple modules such as supplier management, warehouse management, employee management, project management, part management, supply management, inventory management, and employee work management.

The supplier module records basic information about suppliers, including supplier ID, address, and phone number. The supplier ID serves as the Primary key to ensure the uniqueness of each supplier's information. The relationship between suppliers and projects is established through the "Supplier Supplies Project" relationship, which records specific supply details provided by suppliers for projects, such as supply quantity, start time, and end time.

The warehouse module records basic information about warehouses, such as warehouse ID, area, person in charge, and phone number. The warehouse ID serves as the Primary key to ensure the uniqueness of warehouse information. The relationship between warehouses and parts is established through the "Warehouse Inventory Parts" relationship, which records the inventory quantity of parts in each warehouse and links to the part information table through Foreign key. Warehouses are also associated with employees through the "Employee Work Management" module, which records the working relationship between employees and warehouses.

The employee module manages employee information, including employee ID, name, age, job title, and work location. The employee ID serves as the Primary key to uniquely identify each employee. The association between employees and warehouses is achieved through the work location field, indicating the specific warehouse where an employee works.

The project module records basic information about projects, including project ID, budget, and start date. The project ID serves as the Primary key to ensure the uniqueness of projects. The relationship between projects and parts is established through the "Project Requires Parts" relationship, which records the required parts and quantities for each project. Projects are also associated with suppliers through the "Supplier Supplies Project" relationship, managing the materials provided by suppliers for projects.

The part module records information about parts, such as part ID, name, specification, description, and unit price. The part ID serves as the Primary key to ensure the uniqueness of part information. The relationship between parts and warehouses is established through the "Warehouse Inventory Parts" relationship, which records the inventory quantity of parts in warehouses and is associated with the warehouse table through Foreign key.


GOLD:
  Supplier(Address, Phone_Number, Supplier_ID*)  PK(Supplier_ID)
  Project(Budget, Project_ID*, start_Date)  PK(Project_ID)
  Part(Description, Name, Part_ID*, Specification, Unit_Price)  PK(Part_ID)
  Supplier_Supply_Project(End_Time, Project_ID*, Start_Time, Supplier_ID*)  PK(Supplier_ID,Project_ID)  Project_ID->Project(Project_ID); Supplier_ID->Supplier(Supplier_ID)
  Supplier_Supply_Part(Part_ID*, Supplier_ID*, Supply_Quantity)  PK(Supplier_ID,Part_ID)  Part_ID->Part(Part_ID); Supplier_ID->Supplier(Supplier_ID)
  Project_Requires_Parts(Part_ID*, Project_ID*, Quantity)  PK(Project_ID,Part_ID)  Part_ID->Part(Part_ID); Project_ID->Project(Project_ID)
  Warehouse(Area, Person_in_Charge, Phone_Number, Warehouse_ID*)  PK(Warehouse_ID)  Person_in_Charge->Employee(Employee_ID)
  Employee(Age, Employee_ID*, Job_Title, Name, Work_Location)  PK(Employee_ID)  Work_Location->Warehouse(Warehouse_ID)
  Warehouse_Inventory_Parts(Inventory_Quantity, Part_ID*, Warehouse_ID*)  PK(Warehouse_ID,Part_ID)  Part_ID->Part(Part_ID); Warehouse_ID->Warehouse(Warehouse_ID)
GEN:
  Supplier(supplier_id*, address, phone_number)  PK(supplier_id)
  Warehouse(warehouse_id*, area, person_in_charge, phone_number)  PK(warehouse_id)
  Employee(employee_id*, name, age, job_title, work_location)  PK(employee_id)  work_location->Warehouse(warehouse_id)
  Project(project_id*, budget, start_date)  PK(project_id)
  Part(part_id*, name, specification, description, unit_price)  PK(part_id)
  Supplier_Supplies_Project(supplier_id*, project_id*, supply_quantity, start_time, end_time)  PK(supplier_id,project_id)  supplier_id->Supplier(supplier_id); project_id->Project(project_id)
  Warehouse_Inventory_Parts(warehouse_id*, part_id*, inventory_quantity)  PK(warehouse_id,part_id)  warehouse_id->Warehouse(warehouse_id); part_id->Part(part_id)
  Project_Requires_Parts(project_id*, part_id*, required_quantity)  PK(project_id,part_id)  project_id->Project(project_id); part_id->Part(part_id)
MATCHED UNDER OTHER NAME: Project_Requires_Parts.required_quantity~Project_Requires_Parts.Quantity, Supplier_Supplies_Project.end_time~Supplier_Supply_Project.End_Time, Supplier_Supplies_Project.project_id~Supplier_Supply_Project.Project_ID, Supplier_Supplies_Project.start_time~Supplier_Supply_Project.Start_Time, Supplier_Supplies_Project.supplier_id~Supplier_Supply_Project.Supplier_ID
ERRORS:
  67552f0a13602ec03b41a9c9#0 T Supplier_Supply_Part(Part_ID, Supplier_ID, Supply_Quantity)
  67552f0a13602ec03b41a9c9#1 R gold rule not enforced: FK Warehouse(person_in_charge) -> Employee(employee_id)

## 2. 67552f0b13602ec03b41aaec

The course registration system of a university is designed as follows:
A student has information such as Student ID, Name, Date of Birth, Phone Number, Home Address, and Registration Eligibility.
The university offers multiple courses, each with a Course ID, Course Name, Credits, Instructor, Class Time, and Location.
When a student registers for a course, the system first verifies the legality of the provided information and checks the student's degree examination results to confirm registration eligibility.
The degree examination result information includes Result ID, Student ID, Examination Name, Grade, and Examination Date.
If a student is eligible for registration, the student can select courses and proceed with registration. The registration information includes Student ID, Course ID, Registration Time, and Status.
The system stores the registration information in the database and associates the enrolled students with the corresponding courses.
After registration is completed, the system sends a notification of successful registration to the student and sends the registered courses and student information to the academic staff for subsequent management.

GOLD:
  Student(Date_of_Birth, Home_Address, Name, Phone_Number, Registration_Eligibility, Student_ID*)  PK(Student_ID)
  Course(Class_Location, Class_Time, Course_ID*, Course_Name, Credits, Instructor)  PK(Course_ID)
  Degree_Examination_Result(Examination_Date, Examination_Name, Grade, Result_ID*, Student_ID)  PK(Result_ID)  Student_ID->Student(Student_ID)
  Registration(Course_ID*, Registration_Time, Status, Student_ID*)  PK(Student_ID,Course_ID)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)
GEN:
  Student(student_id*, name, date_of_birth, phone_number, home_address, registration_eligibility)  PK(student_id)
  Course(course_id*, course_name, credits, instructor, class_time, location)  PK(course_id)
  Degree_Examination(result_id*, student_id, examination_name, grade, examination_date)  PK(result_id)  student_id->Student(student_id)
  Registration(student_id*, course_id*, registration_time*, status)  PK(student_id,course_id,registration_time)  student_id->Student(student_id); course_id->Course(course_id)
MATCHED UNDER OTHER NAME: Course.location~Course.Class_Location, Degree_Examination.examination_date~Degree_Examination_Result.Examination_Date, Degree_Examination.examination_name~Degree_Examination_Result.Examination_Name, Degree_Examination.grade~Degree_Examination_Result.Grade, Degree_Examination.result_id~Degree_Examination_Result.Result_ID, Degree_Examination.student_id~Degree_Examination_Result.Student_ID
ERRORS:
  67552f0b13602ec03b41aaec#0 R gold rule not enforced: PK Registration(student_id,course_id)
  67552f0b13602ec03b41aaec#1 R rule gold forbids: PK Registration(student_id,course_id,registration_time)

## 3. 67552f0a13602ec03b41a83a

Business service company employee assessment management business requirements description:

A business service company needs to manage employee assessments. Employees have employee numbers, names, genders, phone numbers, and positions. Each assessment needs to record the assessment date, assessment content, and assessment score. The company needs to count the monthly assessment scores of each employee for performance appraisal.

GOLD:
  Employee(Employee_ID*, Gender, Name, Phone_Number, Position)  PK(Employee_ID)
  Assessment_Record(Assessment_Content, Assessment_Date, Assessment_ID*, Assessment_Score, Employee_ID)  PK(Assessment_ID)  Employee_ID->Employee(Employee_ID)
  Employee_Monthly_Assessment_Statistics(Average_Score, Employee_ID*, Month*)  PK(Employee_ID,Month)  Employee_ID->Employee(Employee_ID)
GEN:
  Employee(employee_number*, name, gender, phone_number, position)  PK(employee_number)
  Assessment(employee_number*, assessment_date*, assessment_content, assessment_score)  PK(employee_number,assessment_date)  employee_number->Employee(employee_number)
MATCHED UNDER OTHER NAME: Assessment.assessment_content~Assessment_Record.Assessment_Content, Assessment.assessment_date~Assessment_Record.Assessment_Date, Assessment.assessment_score~Assessment_Record.Assessment_Score, Assessment.employee_number~Assessment_Record.Employee_ID, Employee.employee_number~Employee.Employee_ID
ERRORS:
  67552f0a13602ec03b41a83a#0 T Employee_Monthly_Assessment_Statistics(Average_Score, Employee_ID, Month)
  67552f0a13602ec03b41a83a#1 C Assessment_Record.Assessment_ID
  67552f0a13602ec03b41a83a#2 R rule gold forbids: PK Assessment(employee_number,assessment_date)

## 4. 67552f0a13602ec03b41a8ff

Personnel Management: The system records basic information for personnel, including name and address (street and city). Each employee is identified by a unique ID. Each personnel may have multiple phone numbers; the system records this information and supports multiple records.

Vehicle Management: The system records detailed information for vehicles, including Vehicle Identification Number (VIN), manufacturer, model, year, and driver information. Each vehicle is identified by a unique VIN, and the system supports assigning personnel as drivers for vehicles. Drivers are linked to the Personnel table by a Foreign key to the ID and are updated through cascading updates.

Insurance Management: The system records insurance information for each vehicle, detailing each vehicle's purchased insurance and the specifics of the insurance (Insurance Type ID, Insurance Company Name, Insurance Cost, Insurance Content), along with the specific time of purchase and the validity period of the insurance for the vehicle.

Phone Management: The system allows recording multiple phone numbers for each personnel. Each phone number is associated with personnel via ID and uniquely identified by a composite Primary key of ID and Number. Each phone number's information includes: ID (Foreign key) and Number (phone number).


GOLD:
  Personnel(City, Name, Personnel_ID*, Street)  PK(Personnel_ID)
  Insurance_Type(Insurance_Company_Name, Insurance_Content, Insurance_Cost, Insurance_Type_ID*)  PK(Insurance_Type_ID)
  Vehicle(Driver_ID, Manufacturer, Model, Vin*, Year)  PK(Vin)  Driver_ID->Personnel(Personnel_ID)
  User_Phone_Table(Phone_Number*, User_ID*)  PK(User_ID,Phone_Number)  User_ID->Personnel(Personnel_ID)
  Vehicle_Purchase_Insurance(Insurance_Type_ID*, Purchase_Time*, Validity_Time, Vin*)  PK(Vin,Insurance_Type_ID,Purchase_Time)  Insurance_Type_ID->Insurance_Type(Insurance_Type_ID); Vin->Vehicle(Vin)
GEN:
  Personnel(id*, name, street, city)  PK(id)
  Vehicle(vin*, manufacturer, model, year, driver_id)  PK(vin)  driver_id->Personnel(id)
  Insurance(vin*, insurance_type_id*, insurance_company_name, insurance_cost, insurance_content, purchase_time*, validity_start, validity_end)  PK(vin,insurance_type_id,purchase_time)  vin->Vehicle(vin)
  Phone(id*, number*)  PK(id,number)  id->Personnel(id)
MATCHED UNDER OTHER NAME: Insurance.insurance_company_name~Insurance_Type.Insurance_Company_Name, Insurance.insurance_content~Insurance_Type.Insurance_Content, Insurance.insurance_cost~Insurance_Type.Insurance_Cost, Insurance.insurance_type_id~Insurance_Type.Insurance_Type_ID, Personnel.id~Personnel.Personnel_ID, Phone.id~User_Phone_Table.User_ID, Phone.number~User_Phone_Table.Phone_Number
ERRORS:
  67552f0a13602ec03b41a8ff#0 T Vehicle_Purchase_Insurance(Insurance_Type_ID, Purchase_Time, Validity_Time, Vin)
  67552f0a13602ec03b41a8ff#1 R gold rule not enforced: PK Insurance(insurance_type_id)

## 5. 67552f0a13602ec03b41a95a

This database is used in the death record management module of a medical system, especially community health centers or small hospitals, to record and manage the information of the deceased confirmed by these institutions.

Main functions:

1. Record death information: You can record the personal information of the deceased, including name and unique identification number.

2. Manage inspectors: By recording the identification number of the inspector, you can track which staff member confirmed the death.

3. Update records: Automatically update the last modification time of each record, which helps to track the latest status of the information.

4. Query and statistics: You can query according to the identification number of the deceased or the inspector, and count the death records over a period of time.

GOLD:
  Inspector(Inspector_ID*)  PK(Inspector_ID)
  Death_Record(Death_Record_ID*, Inspector_ID, Last_Modified_Time, Name, Unique_ID)  PK(Death_Record_ID)  Inspector_ID->Inspector(Inspector_ID)
  Confirmed_Death_Record(Death_Record_ID*, Inspector_ID*)  PK(Inspector_ID,Death_Record_ID)  Death_Record_ID->Death_Record(Death_Record_ID); Inspector_ID->Inspector(Inspector_ID)
GEN:
  deceased(deceased_id*, name)  PK(deceased_id)
  death_record(deceased_id*, inspector_id, record_time*, last_modified_time)  PK(deceased_id,record_time)  deceased_id->deceased(deceased_id); inspector_id->inspector(inspector_id)
  inspector(inspector_id*)  PK(inspector_id)
MATCHED UNDER OTHER NAME: death_record.deceased_id~Death_Record.Death_Record_ID, deceased.deceased_id~Confirmed_Death_Record.Death_Record_ID
ERRORS:
  67552f0a13602ec03b41a95a#0 C Death_Record.Name
  67552f0a13602ec03b41a95a#1 C Death_Record.Unique_ID
  67552f0a13602ec03b41a95a#2 C Confirmed_Death_Record.Inspector_ID
  67552f0a13602ec03b41a95a#3 R gold rule not enforced: PK death_record(deceased_id)
  67552f0a13602ec03b41a95a#4 R gold rule not enforced: FK deceased(deceased_id) -> death_record(deceased_id)
  67552f0a13602ec03b41a95a#5 R rule gold forbids: PK deceased(deceased_id)
  67552f0a13602ec03b41a95a#6 R rule gold forbids: FK death_record(deceased_id) -> deceased(deceased_id)

## 6. 67552f0b13602ec03b41aa3a

The functional requirements for a virtual maze game platform are as follows: The system shall manage user basic information, including User ID, Username, Password, Email, and Registration Date. The platform shall provide maze creation functionality, with maze information including Maze ID, Name, Description, Creation Date, and Last Modified Date. Each maze may contain multiple maps, with map information including Map ID, Associated Maze ID, Name, Map Data (e.g., in JSON format), Creation Date, and Last Modified Date. The system shall also support skybox management, with skybox information including Skybox ID, Name, File Path, Description, Creation Date, and Last Modified Date. Users can participate in maze games, with game information including User ID, Maze ID, User Score, Game Start Time, Game End Time, Game Status (e.g., In Progress, Completed, Failed), and Game Creation and Last Modified Date.

GOLD:
  User(Email, Password, Registration_Time, User_ID*, Username)  PK(User_ID)
  Maze(Creation_Date, Description, Last_Modified_Date, Maze_ID*, Name)  PK(Maze_ID)
  Skybox(Creation_Date, Description, File_Path, Last_Modified_Date, Name, Skybox_ID*)  PK(Skybox_ID)
  Map(Associated_Maze_ID, Creation_Date, Last_Modified_Date, Map_Data, Map_ID*, Name)  PK(Map_ID)  Associated_Maze_ID->Maze(Maze_ID)
  User_Game_Record(Game_Creation_Time*, Game_End_Time, Game_Last_Modified_Time, Game_Start_Time, Game_Status, Maze_ID*, User_ID*, User_Score)  PK(User_ID,Maze_ID,Game_Creation_Time)  Maze_ID->Maze(Maze_ID); User_ID->User(User_ID)
GEN:
  User(user_id*, username, password, email, registration_date)  PK(user_id)
  Maze(maze_id*, name, description, creation_date, last_modified_date)  PK(maze_id)
  Map(map_id*, associated_maze_id, name, map_data, creation_date, last_modified_date)  PK(map_id)  associated_maze_id->Maze(maze_id)
  Skybox(skybox_id*, name, file_path, description, creation_date, last_modified_date)  PK(skybox_id)
  Game(user_id*, maze_id*, user_score, game_start_time*, game_end_time, game_status, creation_date, last_modified_date)  PK(user_id,maze_id,game_start_time)  user_id->User(user_id); maze_id->Maze(maze_id)
MATCHED UNDER OTHER NAME: Game.game_end_time~User_Game_Record.Game_End_Time, Game.game_start_time~User_Game_Record.Game_Start_Time, Game.game_status~User_Game_Record.Game_Status, Game.last_modified_date~User_Game_Record.Game_Last_Modified_Time, Game.maze_id~User_Game_Record.Maze_ID, Game.user_id~User_Game_Record.User_ID, Game.user_score~User_Game_Record.User_Score, User.registration_date~User.Registration_Time
ERRORS:
  67552f0b13602ec03b41aa3a#0 C User_Game_Record.Game_Creation_Time
  67552f0b13602ec03b41aa3a#1 R rule gold forbids: PK Game(user_id,maze_id,game_start_time)

## 7. 67552f0a13602ec03b41a918

Business requirement description: Indicator management system
The system is used to manage and track the performance of different users on multiple indicators, aiming to help organizations monitor key performance indicators (KPIs) and the specific data provided by users during the execution process. The system supports the definition of indicators, the association of users with indicators, data submission and update, real-time evaluation and reporting of user performance, and helps managers optimize decision-making.
User management: The system needs to record the basic information of each user, including user ID, name, age, gender, phone number and email address. Each user can be an employee, team or other member of the organization, and the user's information is used for task allocation and data recording in the system.
Indicator definition management: The system will manage multiple indicators, each of which has indicator ID, indicator name, indicator target, indicator description, calculation method and unit. These indicators represent key indicators that need to be tracked and measured (for example, sales, customer satisfaction, etc.), and define how to calculate and measure the goals of these indicators.
User and indicator association management: Each user will be assigned one or more indicators. The table records the relationship between each user and the indicator for which he is responsible, including user ID, indicator ID and allocation time. This relational table supports querying and updating the indicators that the user is responsible for, which can help system administrators view the task allocation of each user.
Indicator data submission and record management: Users regularly submit data related to indicators according to their responsibilities. These data will be recorded in the indicator data record table, including user ID, indicator ID, submission record time, remarks, improvement relative to the last record, and recorded indicator value. Each data record will contain the data submitted by the user, the remarks, and the difference from the last record to help track changes in user performance.
Indicator tracking and improvement analysis: The system can calculate and display the difference between the actual value and the target value of each indicator in real time based on the records submitted by the user. For example, through the improvement relative to the last record, the system can evaluate the user's progress in a certain period of time and provide timely feedback to the user or manager.
Data review and feedback mechanism: The system supports reviewing each submitted data. After the review is passed, the data will be officially stored in the database and the historical record will be kept in the indicator data record. Users can provide detailed instructions through remarks, and managers can conduct data analysis and feedback based on this.


GOLD:
  User(Age, Email, Gender, Name, Phone, User_ID*)  PK(User_ID)
  Indicator(Calculation_method, Indicator_ID*, Indicator_description, Indicator_name, Indicator_target, Unit)  PK(Indicator_ID)
  User_assigned_indicator(Allocation_time*, Indicator_ID*, User_ID*)  PK(User_ID,Indicator_ID,Allocation_time)  Indicator_ID->Indicator(Indicator_ID); User_ID->User(User_ID)
  Indicator_data_record(Improvement_relative_to_the_last_record, Indicator_ID*, Record_indicator_value, Remarks, Submission_record_time*, User_ID*)  PK(User_ID,Indicator_ID,Submission_record_time)  Indicator_ID->Indicator(Indicator_ID); User_ID->User(User_ID)
GEN:
  User(user_id*, name, age, gender, phone_number, email_address)  PK(user_id)
  Indicator(indicator_id*, indicator_name, indicator_target, indicator_description, calculation_method, unit)  PK(indicator_id)
  User_Indicator_Association(user_id*, indicator_id*, allocation_time)  PK(user_id,indicator_id)  user_id->User(user_id); indicator_id->Indicator(indicator_id)
  Indicator_Data_Record(user_id*, indicator_id*, submission_record_time*, remarks, improvement_relative_to_last, recorded_indicator_value)  PK(user_id,indicator_id,submission_record_time)  user_id->User(user_id); indicator_id->Indicator(indicator_id)
MATCHED UNDER OTHER NAME: Indicator_Data_Record.improvement_relative_to_last~Indicator_data_record.Improvement_relative_to_the_last_record, Indicator_Data_Record.recorded_indicator_value~Indicator_data_record.Record_indicator_value, User.email_address~User.Email, User.phone_number~User.Phone, User_Indicator_Association.allocation_time~User_assigned_indicator.Allocation_time, User_Indicator_Association.indicator_id~User_assigned_indicator.Indicator_ID, User_Indicator_Association.user_id~User_assigned_indicator.User_ID
ERRORS:
  67552f0a13602ec03b41a918#0 R rule gold forbids: PK User_Indicator_Association(user_id,indicator_id)

## 8. 67552f0b13602ec03b41aa40

"The electronic commerce system shall support user registration and login, product display, shopping cart functionalities, and order management. During registration, users shall provide information such as username, password, and email, and may browse and query products via keyword search or categorization. Each product shall store details including name, description, price, inventory, and the category it belongs to. Users can add desired products to their shopping cart, and the system shall record the quantity of products and allow users to submit their final orders. Orders shall include basic information such as user ID, order amount, order status, and the times when they were created and updated. Administrators can manage products in the backend by adding, removing, modifying, or deleting listings, and can configure homepage carousels and set promotions for popular or recommended products to enhance product promotion and management."

GOLD:
  User(Email, Password, User_ID*, Username)  PK(User_ID)
  Product(Brief_Description, Inventory, Name, Price, Product_ID*)  PK(Product_ID)
  Shopping_Cart(Belonging_User_ID, Creation_Time, Shopping_Cart_ID*)  PK(Shopping_Cart_ID)  Belonging_User_ID->User(User_ID)
  Order(Order_ID*, Order_Status, Order_Time, Ordering_User, Update_Time)  PK(Order_ID)  Ordering_User->User(User_ID)
  Shopping_Cart_Details(Product_ID*, Quantity, Shopping_Cart_ID*)  PK(Shopping_Cart_ID,Product_ID)  Product_ID->Product(Product_ID); Shopping_Cart_ID->Shopping_Cart(Shopping_Cart_ID)
  Order_Details(Order_ID*, Product_ID*, Quantity, Unit_Price)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
GEN:
  users(username*, password, email)  PK(username)
  categories(category_id*, category_name)  PK(category_id)
  products(product_id*, name, description, price, inventory, category_id)  PK(product_id)  category_id->categories(category_id)
  cart_items(username*, product_id*, quantity)  PK(username,product_id)  username->users(username); product_id->products(product_id)
  orders(order_id*, username, order_amount, order_status, created_time, updated_time)  PK(order_id)  username->users(username)
  order_items(order_id*, product_id*, quantity, unit_price)  PK(order_id,product_id)  order_id->orders(order_id); product_id->products(product_id)
  promotions(promotion_id*, product_id, discount_rate)  PK(promotion_id)  product_id->products(product_id)
  carousels(carousel_id*, product_id, display_order)  PK(carousel_id)  product_id->products(product_id)
MATCHED UNDER OTHER NAME: cart_items.product_id~Shopping_Cart.Shopping_Cart_ID, cart_items.username~Shopping_Cart.Belonging_User_ID, order_items.order_id~Order_Details.Order_ID, order_items.product_id~Order_Details.Product_ID, order_items.quantity~Order_Details.Quantity, order_items.unit_price~Order_Details.Unit_Price, orders.created_time~Order.Order_Time, orders.order_id~Order.Order_ID, orders.order_status~Order.Order_Status, orders.updated_time~Order.Update_Time, orders.username~Order.Ordering_User, products.description~Product.Brief_Description, products.inventory~Product.Inventory, products.name~Product.Name, products.price~Product.Price, products.product_id~Product.Product_ID, users.email~User.Email, users.password~User.Password, users.username~User.Username
ERRORS:
  67552f0b13602ec03b41aa40#0 T Shopping_Cart_Details(Product_ID, Quantity, Shopping_Cart_ID)
  67552f0b13602ec03b41aa40#1 C User.User_ID
  67552f0b13602ec03b41aa40#2 C Shopping_Cart.Creation_Time
  67552f0b13602ec03b41aa40#3 R gold rule not enforced: PK cart_items(product_id)
  67552f0b13602ec03b41aa40#4 R rule gold forbids: PK users(username)
  67552f0b13602ec03b41aa40#5 R rule gold forbids: FK cart_items(username) -> users(username)
  67552f0b13602ec03b41aa40#6 R rule gold forbids: FK cart_items(product_id) -> products(product_id)
  67552f0b13602ec03b41aa40#7 R rule gold forbids: FK orders(username) -> users(username)

## 9. 67552f0a13602ec03b41a966

The teaching management system of a university is as follows: The university has multiple departments, with department information including Department ID and Department Name. Each department has several students, with student information including Student ID, Name, Address, Enrollment Year, Date of Birth, and Department ID. The university also has several professors, with professor information including Professor ID, Name, Office Number, Office Start Time, and Office Duration. The university offers multiple courses, with course information including Course ID, Course Name, Semester, Year, Teaching Professor, Class Day, and Course Duration. Students can register for courses, with registration information including Registration Time, Course ID, and Student ID. The system records student registration information and grade information for management and query purposes.

GOLD:
  Student(Address, Date_of_Birth, Department_ID, Enrollment_Year, Name, Student_ID*)  PK(Student_ID)
  Professor(Name, Office_Duration, Office_Number, Office_Start_Time, Professor_ID*)  PK(Professor_ID)
  Course(Class_Day, Course_Duration, Course_ID*, Name, Semester, Teaching_Professor_ID, Year)  PK(Course_ID)  Teaching_Professor_ID->Professor(Professor_ID)
  Course_Registration(Course_ID*, Grade, Registration_Time*, Student_ID*)  PK(Student_ID,Course_ID,Registration_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)
GEN:
  Department(department_id*, department_name)  PK(department_id)
  Student(student_id*, name, address, enrollment_year, date_of_birth, department_id)  PK(student_id)  department_id->Department(department_id)
  Professor(professor_id*, name, office_number, office_start_time, office_duration)  PK(professor_id)
  Course(course_id*, course_name, semester*, year*, teaching_professor, class_day, course_duration)  PK(course_id,semester,year)  teaching_professor->Professor(professor_id)
  Registration(registration_time, course_id, student_id, grade)    student_id->Student(student_id)
MATCHED UNDER OTHER NAME: Course.course_name~Course.Name, Course.teaching_professor~Course.Teaching_Professor_ID, Registration.course_id~Course_Registration.Course_ID, Registration.grade~Course_Registration.Grade, Registration.registration_time~Course_Registration.Registration_Time, Registration.student_id~Course_Registration.Student_ID
ERRORS:
  67552f0a13602ec03b41a966#0 R gold rule not enforced: PK Course(course_id)
  67552f0a13602ec03b41a966#1 R gold rule not enforced: PK Registration(student_id,course_id,registration_time)
  67552f0a13602ec03b41a966#2 R gold rule not enforced: FK Registration(course_id) -> Course(course_id)
  67552f0a13602ec03b41a966#3 R rule gold forbids: PK Course(course_id,semester,year)

## 10. 67552f0a13602ec03b41a8be

With the popularity of football worldwide, an increasing number of football enthusiasts and related organizations (such as football clubs and event organizers) are seeking dedicated social platforms to communicate, interact, participate in activities, track matches, and join memberships. A dedicated football social platform or membership management system can provide users with a centralized and comprehensive way to manage their social activities, match records, player/team profiles, and event interactions.

Such systems are not only suitable for the majority of football fans but can also serve football clubs, sponsors, and event organizers, assisting them in interacting with members, conducting marketing activities, managing event information, and providing personalized services. The main features include:

User registration and personal information management: including user basic information, social information (such as friends relationships), personal interests, etc.
Membership management: allowing fans or users to become members and enjoy specific services, discounts, and activities.
Team management: users can create teams, join teams, and manage team information, etc.
Match management: including match schedules, match timelines, match results, etc.

GOLD:
  General_User_Information(Account, Age, Email, Gender, Name, Password, Phone, User_ID*)  PK(User_ID)
  Member_Information(Member_ID*, Member_Level, Status, Validity_End, Validity_Start)  PK(Member_ID)
  Team_Information(Team_Creation_Time, Team_ID*, Team_Leader_ID, Team_Name, Total_Team_Members)  PK(Team_ID)  Team_Leader_ID->General_User_Information(User_ID)
  Football_Player_Information(Affiliated_Team_ID*, Football_Player_ID*)  PK(Football_Player_ID,Affiliated_Team_ID)  Affiliated_Team_ID->Team_Information(Team_ID); Football_Player_ID->General_User_Information(User_ID)
  Match_Information(Away_Team_ID, Home_Team_ID, Match_ID*, Match_Location, Match_Result, Match_Time)  PK(Match_ID)  Away_Team_ID->Team_Information(Team_ID); Home_Team_ID->Team_Information(Team_ID)
GEN:
  users(user_id*, username, email, registration_date, interests)  PK(user_id)
  friends(user_id*, friend_id*)  PK(user_id,friend_id)  user_id->users(user_id); friend_id->users(user_id)
  clubs(club_id*, club_name, founded_date)  PK(club_id)
  memberships(user_id*, club_id*, start_date, end_date, discount_level)  PK(user_id,club_id)  user_id->users(user_id); club_id->clubs(club_id)
  teams(team_id*, team_name, club_id)  PK(team_id)  club_id->clubs(club_id)
  team_members(team_id*, user_id*, join_date)  PK(team_id,user_id)  team_id->teams(team_id); user_id->users(user_id)
  matches(match_id*, home_team_id, away_team_id, match_date, home_score, away_score, status)  PK(match_id)  home_team_id->teams(team_id); away_team_id->teams(team_id)
  events(event_id*, event_name, organizer_id, event_date)  PK(event_id)  organizer_id->users(user_id)
  event_participants(event_id*, user_id*, join_time)  PK(event_id,user_id)  event_id->events(event_id); user_id->users(user_id)
MATCHED UNDER OTHER NAME: matches.away_score~Match_Information.Match_Result, matches.away_team_id~Match_Information.Away_Team_ID, matches.home_team_id~Match_Information.Home_Team_ID, matches.match_date~Match_Information.Match_Time, matches.match_id~Match_Information.Match_ID, memberships.discount_level~Member_Information.Member_Level, memberships.end_date~Member_Information.Validity_End, memberships.start_date~Member_Information.Validity_Start, memberships.user_id~Member_Information.Member_ID, team_members.team_id~Football_Player_Information.Affiliated_Team_ID, team_members.user_id~Football_Player_Information.Football_Player_ID, teams.club_id~Team_Information.Team_Leader_ID, teams.team_id~Team_Information.Team_ID, teams.team_name~Team_Information.Team_Name, users.email~General_User_Information.Email, users.user_id~General_User_Information.User_ID, users.username~General_User_Information.Name
ERRORS:
  67552f0a13602ec03b41a8be#0 C General_User_Information.Account
  67552f0a13602ec03b41a8be#1 C General_User_Information.Age
  67552f0a13602ec03b41a8be#2 C General_User_Information.Gender
  67552f0a13602ec03b41a8be#3 C General_User_Information.Password
  67552f0a13602ec03b41a8be#4 C General_User_Information.Phone
  67552f0a13602ec03b41a8be#5 C Member_Information.Status
  67552f0a13602ec03b41a8be#6 C Team_Information.Team_Creation_Time
  67552f0a13602ec03b41a8be#7 C Team_Information.Total_Team_Members
  67552f0a13602ec03b41a8be#8 C Match_Information.Match_Location
  67552f0a13602ec03b41a8be#9 R gold rule not enforced: PK memberships(user_id)
  67552f0a13602ec03b41a8be#10 R gold rule not enforced: FK teams(club_id) -> users(user_id)
  67552f0a13602ec03b41a8be#11 R rule gold forbids: FK memberships(user_id) -> users(user_id)

## 11. 67552f0b13602ec03b41aa4b

System Requirements Function Description

This system is a seismometer calibration information management system based on B/S architecture, which is mainly designed for users of provincial seismic stations and central stations. The main functions of the system include:

1. Data entry function:
Enter the calibration-related information of the seismometer, such as mechanical period, equivalent pendulum length, moment of inertia, calibration coil sensitivity, comparison results, vibration table test results, etc.

2. Data query function:
Query the calibration information of the station seismometer, such as calibration time, amplitude, width, etc.
Query the historical results of seismometer calibration and conduct statistical analysis.

3. User management function:
Manage user information, including user name, password, name, earthquake monitoring center station, etc.
Through permission access control, different user roles can access different interfaces. Ordinary users mainly have the authority to query, edit and their own related information, and administrator users have the authority to edit and manage various functions.

4. System management function:
Manage personnel information, seismometer voltage sensitivity, seismometer calibration coil sensitivity, moment of inertia, equivalent pendulum length and other aspects of information.

GOLD:
  User(Affiliated_Earthquake_Monitoring_Center_Station, Name, Password, User_Name*)  PK(User_Name)
  Seismometer_Calibration_Information(Amplitude, Calibration_Coil_Sensitivity, Calibration_Time*, Equivalent_Pendulum_Length, Mechanical_Cycle, Moment_of_Inertia, Ratio_Test_Result, Vibration_Table_Test_Result, Width)  PK(Calibration_Time)
  System_Management_Information(Equivalent_Pendulum_Length, Moment_of_Inertia, Personnel_Information*, Seismometer_Calibration_Coil_Sensitivity, Seismometer_Voltage_Sensitivity)  PK(Personnel_Information)
  User_Role_Access_Control(Calibration_Time*, Role, User_Name*)  PK(User_Name,Calibration_Time)  Calibration_Time->Seismometer_Calibration_Information(Calibration_Time); User_Name->User(User_Name)
GEN:
  users(user_id*, username, password, name, station, role)  PK(user_id)
  seismometers(seismometer_id*, mechanical_period, equivalent_pendulum_length, moment_of_inertia, calibration_coil_sensitivity, voltage_sensitivity)  PK(seismometer_id)
  calibrations(seismometer_id*, calibration_time*, amplitude, width, comparison_results, vibration_table_test_results)  PK(seismometer_id,calibration_time)  seismometer_id->seismometers(seismometer_id)
MATCHED UNDER OTHER NAME: calibrations.amplitude~Seismometer_Calibration_Information.Amplitude, calibrations.calibration_time~Seismometer_Calibration_Information.Calibration_Time, calibrations.vibration_table_test_results~Seismometer_Calibration_Information.Vibration_Table_Test_Result, calibrations.width~Seismometer_Calibration_Information.Width, seismometers.calibration_coil_sensitivity~System_Management_Information.Seismometer_Calibration_Coil_Sensitivity, seismometers.equivalent_pendulum_length~System_Management_Information.Equivalent_Pendulum_Length, seismometers.moment_of_inertia~System_Management_Information.Moment_of_Inertia, seismometers.seismometer_id~System_Management_Information.Personnel_Information, seismometers.voltage_sensitivity~System_Management_Information.Seismometer_Voltage_Sensitivity, users.name~User.Name, users.password~User.Password, users.station~User.Affiliated_Earthquake_Monitoring_Center_Station, users.user_id~User.User_Name
ERRORS:
  67552f0b13602ec03b41aa4b#0 T User_Role_Access_Control(Calibration_Time, Role, User_Name)
  67552f0b13602ec03b41aa4b#1 C Seismometer_Calibration_Information.Calibration_Coil_Sensitivity
  67552f0b13602ec03b41aa4b#2 C Seismometer_Calibration_Information.Equivalent_Pendulum_Length
  67552f0b13602ec03b41aa4b#3 C Seismometer_Calibration_Information.Mechanical_Cycle
  67552f0b13602ec03b41aa4b#4 C Seismometer_Calibration_Information.Moment_of_Inertia
  67552f0b13602ec03b41aa4b#5 C Seismometer_Calibration_Information.Ratio_Test_Result
  67552f0b13602ec03b41aa4b#6 R gold rule not enforced: PK calibrations(calibration_time)

## 12. 67552f0b13602ec03b41ab2c

Business Requirements:
1.Customer: Each customer needs to record basic information, including Customer ID, Name, Phone, and Address.
2.Sales Order: Each customer can have multiple sales orders. Each sales order contains Order ID, Customer ID, Pizza ID, Quantity, Expected Delivery Date, and Order Status.
3.Pizza: Each type of pizza needs to record Pizza ID, Flavor, Ingredients, and Stock. Pizza ID is the Primary key used to uniquely identify each pizza.
4.Production Plan: A production plan is generated based on sales orders. Each production plan records Order ID, Pizza ID, Production Sequence, and Production Quantity.
5.Income/Expenditure: Records each income or expenditure. The record includes Record ID, Type (Income or Expenditure), Amount, Time, Description, and the related Pizza ID. Each income/expenditure record can be associated with multiple pizzas, for tracking and analyzing financial data related to pizzas.
6.Delivery Content: Records the delivery information for each order, including Record ID, Order ID, Delivery Time, and Delivery Status. Each delivery record is associated with a sales order and records the delivery details.



GOLD:
  Customer(Address, Customer_ID*, Name, Phone)  PK(Customer_ID)
  Pizza(Flavor, Ingredients, Pizza_ID*, Stock)  PK(Pizza_ID)
  Sales_Order(Customer_ID, Expected_Delivery_Date, Order_ID*, Status)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Income_Expenditure(Amount, Description, Pizza_ID, Record_ID*, Time, Type)  PK(Record_ID)  Pizza_ID->Pizza(Pizza_ID)
  Production_Plan(Order_ID*, Pizza_ID*, Production_Quantity, Production_Sequence)  PK(Order_ID,Pizza_ID)  Order_ID->Sales_Order(Order_ID); Pizza_ID->Pizza(Pizza_ID)
  Delivery_Content(Delivery_Time, Order_ID, Record_ID*, Status)  PK(Record_ID)  Order_ID->Sales_Order(Order_ID)
GEN:
  Customer(customer_id*, name, phone, address)  PK(customer_id)
  SalesOrder(order_id*, customer_id, pizza_id*, quantity, expected_delivery_date, order_status)  PK(order_id,pizza_id)  customer_id->Customer(customer_id); pizza_id->Pizza(pizza_id)
  Pizza(pizza_id*, flavor, ingredients, stock)  PK(pizza_id)
  ProductionPlan(order_id*, pizza_id*, production_sequence*, production_quantity)  PK(order_id,pizza_id,production_sequence)  order_id,pizza_id->SalesOrder(order_id,pizza_id)
  IncomeExpenditure(record_id*, type, amount, time, description, pizza_id)  PK(record_id)  pizza_id->Pizza(pizza_id)
  DeliveryContent(record_id*, order_id, delivery_time, delivery_status)  PK(record_id)
MATCHED UNDER OTHER NAME: DeliveryContent.delivery_status~Delivery_Content.Status, DeliveryContent.delivery_time~Delivery_Content.Delivery_Time, DeliveryContent.order_id~Delivery_Content.Order_ID, DeliveryContent.record_id~Delivery_Content.Record_ID, IncomeExpenditure.amount~Income_Expenditure.Amount, IncomeExpenditure.description~Income_Expenditure.Description, IncomeExpenditure.pizza_id~Income_Expenditure.Pizza_ID, IncomeExpenditure.record_id~Income_Expenditure.Record_ID, IncomeExpenditure.time~Income_Expenditure.Time, IncomeExpenditure.type~Income_Expenditure.Type, ProductionPlan.order_id~Production_Plan.Order_ID, ProductionPlan.pizza_id~Production_Plan.Pizza_ID, ProductionPlan.production_quantity~Production_Plan.Production_Quantity, ProductionPlan.production_sequence~Production_Plan.Production_Sequence, SalesOrder.customer_id~Sales_Order.Customer_ID, SalesOrder.expected_delivery_date~Sales_Order.Expected_Delivery_Date, SalesOrder.order_id~Sales_Order.Order_ID, SalesOrder.order_status~Sales_Order.Status
ERRORS:
  67552f0b13602ec03b41ab2c#0 R gold rule not enforced: PK SalesOrder(order_id)
  67552f0b13602ec03b41ab2c#1 R gold rule not enforced: PK ProductionPlan(order_id,pizza_id)
  67552f0b13602ec03b41ab2c#2 R gold rule not enforced: FK ProductionPlan(order_id) -> SalesOrder(order_id)
  67552f0b13602ec03b41ab2c#3 R gold rule not enforced: FK ProductionPlan(pizza_id) -> Pizza(pizza_id)
  67552f0b13602ec03b41ab2c#4 R gold rule not enforced: FK DeliveryContent(order_id) -> SalesOrder(order_id)
  67552f0b13602ec03b41ab2c#5 R rule gold forbids: PK ProductionPlan(order_id,pizza_id,production_sequence)

## 13. 67552f0b13602ec03b41aa49

Device Management System Requirements: This is a device management system. In terms of device management, the system supports the input of device information via a mobile application, including product name, device model, person in charge, group, type, usage location, department, IP address, and device images. A unique QR code is generated for each device, enabling a one-device-one-code system, and records the creation and update times of each device. The system also supports the printing and pasting of QR code labels. In terms of user management, the system maintains each user’s basic information, including a unique user ID, name, role, contact information, and account status. For device inventory management, the system supports exporting in-use device information, including device ID, inventory person ID, inventory time, and device location. In terms of device maintenance, staff can submit maintenance requests, including device ID, requester ID, maintenance time, maintenance content, handling status, handling personnel, handling time, and remarks. After submitting a maintenance request, the system assigns maintenance personnel to handle it and records the maintenance details, including device ID, maintenance personnel ID, maintenance time, maintenance content, maintenance results, user satisfaction, and remarks. The system also regularly updates and records the status information for each device, including current status, last update time, and remarks, to ensure the accuracy and efficiency of device management.

GOLD:
  Device(Creation_Time, Department, Device_ID*, Device_Image, Device_Model, Group, IP_Address, Person_in_Charge, Product_Name, QR_Code, Type, Update_Time, Usage_Location)  PK(Device_ID)
  User(Account_Status, Contact_Information, Name, Role, User_ID*)  PK(User_ID)
  Device_Status(Current_Status, Device_ID*, Last_Update, Remarks)  PK(Device_ID)  Device_ID->Device(Device_ID)
  Device_Maintenance(Device_ID*, Maintenance_Content, Maintenance_Person_ID*, Maintenance_Result, Maintenance_Time*, Remarks, User_Satisfaction)  PK(Device_ID,Maintenance_Person_ID,Maintenance_Time)  Device_ID->Device(Device_ID); Maintenance_Person_ID->User(User_ID)
  Device_Repair_Request(Device_ID*, Handling_Personnel, Handling_Status, Handling_Time, Remarks, Request_Content, Request_Time*, Requester_ID*)  PK(Requester_ID,Device_ID,Request_Time)  Device_ID->Device(Device_ID); Requester_ID->User(User_ID)
  Device_Inventory(Device_ID*, Device_Location, Inventory_Person_ID*, Inventory_Time*)  PK(Inventory_Person_ID,Device_ID,Inventory_Time)  Device_ID->Device(Device_ID); Inventory_Person_ID->User(User_ID)
GEN:
  device(device_id*, qr_code, product_name, device_model, person_in_charge, group, type, usage_location, department, ip_address, device_images, creation_time, update_time, current_status, last_update_time, status_remarks)  PK(device_id)
  user(user_id*, name, role, contact_info, account_status)  PK(user_id)
  inventory_record(device_id*, inventory_person_id, inventory_time*, device_location)  PK(device_id,inventory_time)  inventory_person_id->user(user_id); device_id->device(device_id)
  maintenance_request(device_id*, requester_id*, maintenance_time*, maintenance_content, handling_status, handling_personnel, handling_time, remarks)  PK(device_id,maintenance_time,requester_id)  requester_id->user(user_id); device_id->device(device_id); handling_personnel->user(user_id)
  maintenance_detail(device_id*, maintenance_personnel_id*, maintenance_time*, maintenance_content, maintenance_results, user_satisfaction, remarks)  PK(device_id,maintenance_time,maintenance_personnel_id)  maintenance_personnel_id->user(user_id); device_id->device(device_id)
MATCHED UNDER OTHER NAME: device.device_images~Device.Device_Image, inventory_record.device_id~Device_Inventory.Device_ID, inventory_record.device_location~Device_Inventory.Device_Location, inventory_record.inventory_person_id~Device_Inventory.Inventory_Person_ID, inventory_record.inventory_time~Device_Inventory.Inventory_Time, maintenance_detail.device_id~Device_Maintenance.Device_ID, maintenance_detail.maintenance_content~Device_Maintenance.Maintenance_Content, maintenance_detail.maintenance_personnel_id~Device_Maintenance.Maintenance_Person_ID, maintenance_detail.maintenance_results~Device_Maintenance.Maintenance_Result, maintenance_detail.maintenance_time~Device_Maintenance.Maintenance_Time, maintenance_detail.remarks~Device_Maintenance.Remarks, maintenance_detail.user_satisfaction~Device_Maintenance.User_Satisfaction, maintenance_request.device_id~Device_Repair_Request.Device_ID, maintenance_request.handling_personnel~Device_Repair_Request.Handling_Personnel, maintenance_request.handling_status~Device_Repair_Request.Handling_Status, maintenance_request.handling_time~Device_Repair_Request.Handling_Time, maintenance_request.maintenance_content~Device_Repair_Request.Request_Content, maintenance_request.maintenance_time~Device_Repair_Request.Request_Time, maintenance_request.remarks~Device_Repair_Request.Remarks, maintenance_request.requester_id~Device_Repair_Request.Requester_ID, user.contact_info~User.Contact_Information
ERRORS:
  67552f0b13602ec03b41aa49#0 T Device_Status(Current_Status, Device_ID, Last_Update, Remarks)
  67552f0b13602ec03b41aa49#1 R rule gold forbids: PK inventory_record(device_id,inventory_time)
  67552f0b13602ec03b41aa49#2 R rule gold forbids: FK maintenance_request(handling_personnel) -> user(user_id)

## 14. 67552f0a13602ec03b41a7aa

The agricultural machinery and equipment management system needs to manage the machinery and equipment of multiple farms. Each equipment has equipment ID, name, model, purchase date, usage status (such as "normal", "maintenance", "disabled", etc.), maintenance record and operator. Each farm has farm ID, name, address and contact information. Each maintenance record includes equipment ID, maintenance date, maintenance type (such as "routine inspection", "fault repair", etc.), operator and maintenance result (such as "completed", "uncompleted", etc.). It is necessary to record the basic information of the operator (operator ID, name, phone number) to facilitate the tracing of operation records.

GOLD:
  Farm(Address, Contact_Information, Farm_ID*, Name)  PK(Farm_ID)
  Operator(Name, Operator_ID*, Phone)  PK(Operator_ID)
  Equipment(Equipment_ID*, Farm_ID, Model, Name, Purchase_Date, Usage_Status)  PK(Equipment_ID)  Farm_ID->Farm(Farm_ID)
  Maintenance_Record(Equipment_ID, Maintenance_Date, Maintenance_Result, Maintenance_Type, Operator_ID)    Equipment_ID->Equipment(Equipment_ID); Operator_ID->Operator(Operator_ID)
GEN:
  farm(farm_id*, name, address, contact_info)  PK(farm_id)
  equipment(equipment_id*, name, model, purchase_date, usage_status, farm_id, operator_id)  PK(equipment_id)  farm_id->farm(farm_id); operator_id->operator(operator_id)
  operator(operator_id*, name, phone_number)  PK(operator_id)
  maintenance_record(equipment_id*, maintenance_date*, maintenance_type, operator_id, maintenance_result)  PK(equipment_id,maintenance_date)  equipment_id->equipment(equipment_id); operator_id->operator(operator_id)
MATCHED UNDER OTHER NAME: farm.contact_info~Farm.Contact_Information, operator.phone_number~Operator.Phone
ERRORS:
  67552f0a13602ec03b41a7aa#0 R rule gold forbids: PK maintenance_record(equipment_id,maintenance_date)

## 15. 67552f0a13602ec03b41a7ac

The Agricultural Meteorological Data Management System needs to record meteorological data from multiple weather stations. Each weather station can observe weather changes.
- Each weather station has a Weather Station ID, name, location, person in charge, and contact information.
- Each record includes Weather Station ID, recording date, temperature, humidity, precipitation, wind speed, and wind direction.
- Each farm can subscribe to data from multiple weather stations, recording the subscription date and unsubscription date.

GOLD:
  Weather_Station(Contact_Information, Location, Name, Person_in_Charge, Weather_Station_ID*)  PK(Weather_Station_ID)
  Meteorological_Data(Data_ID*, Humidity, Precipitation, Recording_Date, Temperature, Weather_Station_ID, Wind_Direction, Wind_Speed)  PK(Data_ID)  Weather_Station_ID->Weather_Station(Weather_Station_ID)
  Subscription_Data(Farm_Name*, Subscription_Date, Unsubscription_Date, Weather_Station_ID*)  PK(Farm_Name,Weather_Station_ID)  Weather_Station_ID->Weather_Station(Weather_Station_ID)
GEN:
  weather_station(weather_station_id*, name, location, person_in_charge, contact_information)  PK(weather_station_id)
  weather_record(weather_station_id*, recording_date*, temperature, humidity, precipitation, wind_speed, wind_direction)  PK(weather_station_id,recording_date)  weather_station_id->weather_station(weather_station_id)
  farm(farm_id*, name)  PK(farm_id)
  subscription(farm_id*, weather_station_id*, subscription_date, unsubscription_date)  PK(farm_id,weather_station_id)  farm_id->farm(farm_id); weather_station_id->weather_station(weather_station_id)
MATCHED UNDER OTHER NAME: subscription.farm_id~Subscription_Data.Farm_Name, subscription.subscription_date~Subscription_Data.Subscription_Date, subscription.unsubscription_date~Subscription_Data.Unsubscription_Date, subscription.weather_station_id~Subscription_Data.Weather_Station_ID, weather_record.humidity~Meteorological_Data.Humidity, weather_record.precipitation~Meteorological_Data.Precipitation, weather_record.recording_date~Meteorological_Data.Recording_Date, weather_record.temperature~Meteorological_Data.Temperature, weather_record.weather_station_id~Meteorological_Data.Weather_Station_ID, weather_record.wind_direction~Meteorological_Data.Wind_Direction, weather_record.wind_speed~Meteorological_Data.Wind_Speed
ERRORS:
  67552f0a13602ec03b41a7ac#0 C Meteorological_Data.Data_ID
  67552f0a13602ec03b41a7ac#1 R rule gold forbids: PK weather_record(weather_station_id,recording_date)

## 16. 67552f0a13602ec03b41a817

Land Management System Functionalities:

The primary functions of a land management system include managing land resources, tracking project usage, and recording land changes. The system supports the management of land information, project usage records, and changes to the land to facilitate comprehensive land resource management and optimization. Below is a detailed business description:

Land Resource Management:

The system can manage basic land information, including land location and overall area, ensuring that the allocation, management, and use of land resources are effectively recorded and tracked.

Project Management and Land Usage:

The system can record information about the land used by each project, including the project's name, location, purpose, and responsible person. During land usage by a project, the system tracks the area of land used, years of usage, and current status in detail. These details ensure that the use of land resources matches project requirements and allows for timely adjustments to land usage strategies.

Land Change Records:

The system can record detailed information about each land change, including the content of the change, reason for the change, costs associated, and the time of the change. Each land change incurs costs, and the system can track the costs of these changes and analyze the specific reasons and contexts for the changes.

Land Usage Tracking:

The system can comprehensively track the usage of land for each project, including recording the area of land used, years of usage, and the current state of the land. Additionally, the system tracks each record's personnel and timing, ensuring transparency and standardization in land usage.

Through these functionalities, the system helps management departments clearly understand the status of land usage, changes, and related costs, thereby better planning and making decisions regarding land resources. Moreover, the system ensures that all aspects of land changes and project implementation are thoroughly recorded and reviewed, enhancing management efficiency and accuracy.

GOLD:
  Land(Land_ID*, Land_Location, Total_Land_Area)  PK(Land_ID)
  Project(Project_ID*, Project_Location, Project_Name, Purpose, Responsible_Person)  PK(Project_ID)
  Land_Change(Change_Content, Change_Cost, Change_ID*, Change_Reason, Change_Time, Land_ID)  PK(Change_ID)  Land_ID->Land(Land_ID)
  Land_Usage_Status(Current_Status, Land_ID*, Land_Usage_Area, Project_ID*, Record_Personnel, Record_Time*, Usage_Years)  PK(Land_ID,Project_ID,Record_Time)  Land_ID->Land(Land_ID); Project_ID->Project(Project_ID)
GEN:
  land(land_id*, location, total_area)  PK(land_id)
  project(project_id*, name, location, purpose, responsible_person)  PK(project_id)
  project_land_usage(land_id*, project_id*, usage_start_year*, years_of_usage, used_area, current_status, recorded_by, recorded_time)  PK(land_id,project_id,usage_start_year)  land_id->land(land_id); project_id->project(project_id)
  land_change(land_id*, change_time*, change_content, change_reason, cost)  PK(land_id,change_time)  land_id->land(land_id)
MATCHED UNDER OTHER NAME: land.location~Land.Land_Location, land.total_area~Land.Total_Land_Area, land_change.cost~Land_Change.Change_Cost, project.location~Project.Project_Location, project.name~Project.Project_Name, project_land_usage.current_status~Land_Usage_Status.Current_Status, project_land_usage.land_id~Land_Usage_Status.Land_ID, project_land_usage.project_id~Land_Usage_Status.Project_ID, project_land_usage.recorded_time~Land_Usage_Status.Record_Time, project_land_usage.usage_start_year~Land_Usage_Status.Usage_Years, project_land_usage.used_area~Land_Usage_Status.Land_Usage_Area
ERRORS:
  67552f0a13602ec03b41a817#0 C Land_Change.Change_ID
  67552f0a13602ec03b41a817#1 C Land_Usage_Status.Record_Personnel
  67552f0a13602ec03b41a817#2 R gold rule not enforced: PK project_land_usage(land_id,project_id,recorded_time)
  67552f0a13602ec03b41a817#3 R rule gold forbids: PK project_land_usage(land_id,project_id,usage_start_year)
  67552f0a13602ec03b41a817#4 R rule gold forbids: PK land_change(land_id,change_time)

## 17. 67552f0a13602ec03b41a8b2

Business Requirements Description:
This system is designed to manage and monitor the description information of various services. Each service has a unique service ID, a base URL (base_url), and a health check URL (health_url). The system tracks the service’s status, creation time, and update time. Each service can have multiple description entries, each with a description ID (sd_id), service ID, description set ID (set_id), description content, creation time, and update time. The system supports service registration, management of description information, and monitoring of service status.

GOLD:
  Service(base_url, creation_time, health_url, service_ID*, status, update_time)  PK(service_ID)
  Service_Description(creation_time, description, sd_id*, service_ID, set_id*, update_time)  PK(set_id,sd_id)  service_ID->Service(service_ID)
GEN:
  service(service_id*, base_url, health_url, status, creation_time, update_time)  PK(service_id)
  service_description(sd_id*, service_id, set_id, description_content, creation_time, update_time)  PK(sd_id)  service_id->service(service_id)
MATCHED UNDER OTHER NAME: service_description.description_content~Service_Description.description
ERRORS:
  67552f0a13602ec03b41a8b2#0 R rule gold forbids: PK service_description(sd_id)

## 18. 67552f0b13602ec03b41aa5f

The meteorological information management system is designed to record and manage meteorological station information, historical evolution information, operator information, and audit records. Meteorological station information includes Station ID, Station Type (such as national station, regional station, marine station, sounding station, etc.), Station Name, Latitude, Longitude, Elevation, Geographic Environment Description, Observation Elements List, Observation Instrument Name and Model, Observation Time, Observation Record Medium, Observation Standards, and other relevant information. Historical evolution information includes Change ID, Station ID, Change Type (such as station name, station number, station location, observation elements, observation instruments, observation time, observation record medium, observation standards, etc.), Old Value, New Value, Start Time, End Time, Reason for Change, Operator ID, Operation Time, and Operation Status (such as pending selection, selected, historical data, etc.). Operator information includes Operator ID, Operator Name, Operator Level (such as provincial, city, county), Operator Role (such as system administrator, city and county user, etc.), Operator Email, and Operator Phone. Audit records include Change ID, Operator ID, Audit Time, Audit Status (such as approved, not approved), and Audit Comments. The system shall support operators in making changes to meteorological station information, recording historical evolutions, submitting audit requests, and auditors in reviewing change records and recording audit results. Each meteorological station can have multiple historical evolution records, each of which requires auditing, and each operator can submit multiple change records and participate in audits. The system shall be able to generate station change reports based on historical evolution information and record audit status and operators' operation history.

GOLD:
  Meteorological_Station(Elevation, Geographic_Environment_Description, Latitude, Longitude, Observation_Elements_List, Observation_Instrument_Name_and_Model, Observation_Record_Medium, Observation_Standards, Observation_Time, Station_ID*, Station_Name, Station_Type)  PK(Station_ID)
  Operator(Email, Level, Name, Operator_ID*, Phone, Role)  PK(Operator_ID)
  Historical_Evolution_Information(Belonging_Station_ID, Change_ID*, Change_Type, End_Time, New_Value, Old_Value, Operation_Status, Operation_Time, Operator_ID, Reason_for_Change, Start_Time, Station_ID)  PK(Change_ID)  Belonging_Station_ID->Meteorological_Station(Station_ID)
  Audit_Information(Audit_Comments, Audit_Status, Audit_Time*, Change_ID*, Operator_ID*)  PK(Change_ID,Operator_ID,Audit_Time)  Change_ID->Historical_Evolution_Information(Change_ID); Operator_ID->Operator(Operator_ID)
GEN:
  Meteorological_Station(Station_ID*, Station_Type, Station_Name, Latitude, Longitude, Elevation, Geographic_Environment_Description, Observation_Elements_List, Observation_Instrument_Name, Observation_Instrument_Model, Observation_Time, Observation_Record_Medium, Observation_Standards)  PK(Station_ID)
  Historical_Evolution(Change_ID*, Station_ID, Change_Type, Old_Value, New_Value, Start_Time, End_Time, Reason_for_Change, Operator_ID, Operation_Time, Operation_Status)  PK(Change_ID)  Station_ID->Meteorological_Station(Station_ID); Operator_ID->Operator(Operator_ID)
  Operator(Operator_ID*, Operator_Name, Operator_Level, Operator_Role, Operator_Email, Operator_Phone)  PK(Operator_ID)
  Audit_Record(Change_ID*, Operator_ID*, Audit_Time, Audit_Status, Audit_Comments)  PK(Change_ID,Operator_ID)  Change_ID->Historical_Evolution(Change_ID); Operator_ID->Operator(Operator_ID)
MATCHED UNDER OTHER NAME: Audit_Record.Audit_Comments~Audit_Information.Audit_Comments, Audit_Record.Audit_Status~Audit_Information.Audit_Status, Audit_Record.Audit_Time~Audit_Information.Audit_Time, Audit_Record.Change_ID~Audit_Information.Change_ID, Audit_Record.Operator_ID~Audit_Information.Operator_ID, Historical_Evolution.Change_ID~Historical_Evolution_Information.Change_ID, Historical_Evolution.Change_Type~Historical_Evolution_Information.Change_Type, Historical_Evolution.End_Time~Historical_Evolution_Information.End_Time, Historical_Evolution.New_Value~Historical_Evolution_Information.New_Value, Historical_Evolution.Old_Value~Historical_Evolution_Information.Old_Value, Historical_Evolution.Operation_Status~Historical_Evolution_Information.Operation_Status, Historical_Evolution.Operation_Time~Historical_Evolution_Information.Operation_Time, Historical_Evolution.Operator_ID~Historical_Evolution_Information.Operator_ID, Historical_Evolution.Reason_for_Change~Historical_Evolution_Information.Reason_for_Change, Historical_Evolution.Start_Time~Historical_Evolution_Information.Start_Time, Historical_Evolution.Station_ID~Historical_Evolution_Information.Station_ID, Meteorological_Station.Observation_Instrument_Name~Meteorological_Station.Observation_Instrument_Name_and_Model, Operator.Operator_Email~Operator.Email, Operator.Operator_Level~Operator.Level, Operator.Operator_Name~Operator.Name, Operator.Operator_Phone~Operator.Phone, Operator.Operator_Role~Operator.Role
ERRORS:
  67552f0b13602ec03b41aa5f#0 C Historical_Evolution_Information.Belonging_Station_ID
  67552f0b13602ec03b41aa5f#1 R rule gold forbids: PK Audit_Record(Change_ID,Operator_ID)
  67552f0b13602ec03b41aa5f#2 R rule gold forbids: FK Historical_Evolution(Station_ID) -> Meteorological_Station(Station_ID)
  67552f0b13602ec03b41aa5f#3 R rule gold forbids: FK Historical_Evolution(Operator_ID) -> Operator(Operator_ID)

## 19. 67552f0a13602ec03b41a7ff

The news publishing company needs to manage the submission, review, and publishing process of news articles. Each reporter can submit multiple articles, and each article needs to be reviewed by an editor. After passing the review, the article is published by a publisher. The system needs to record the submission time, review time, and publishing time of each article, as well as the information of the reporter, editor, and publisher.


GOLD:
  Reporter(Email, Phone, Reporter_ID*, Reporter_Name)  PK(Reporter_ID)
  News_Article(Article_Content, Article_ID*, Article_Title, Publish_Time, Review_Time, Submission_Time)  PK(Article_ID)
  Editor(Editor_ID*, Editor_Name, Email, Phone)  PK(Editor_ID)
  Publisher(Email, Phone, Publisher_ID*, Publisher_Name)  PK(Publisher_ID)
  Article_Reporter_Table(Article_ID*, Reporter_ID*)  PK(Article_ID,Reporter_ID)  Article_ID->News_Article(Article_ID); Reporter_ID->Reporter(Reporter_ID)
  Article_Editor_Table(Article_ID*, Editor_ID*)  PK(Article_ID,Editor_ID)  Article_ID->News_Article(Article_ID); Editor_ID->Editor(Editor_ID)
  Article_Publisher_Table(Article_ID*, Publisher_ID*)  PK(Article_ID,Publisher_ID)  Article_ID->News_Article(Article_ID); Publisher_ID->Publisher(Publisher_ID)
GEN:
  reporter(reporter_id*, name)  PK(reporter_id)
  editor(editor_id*, name)  PK(editor_id)
  publisher(publisher_id*, name)  PK(publisher_id)
  article(article_id*, title, content, reporter_id, editor_id, publisher_id, submission_time, review_time, publishing_time)  PK(article_id)  reporter_id->reporter(reporter_id); editor_id->editor(editor_id); publisher_id->publisher(publisher_id)
MATCHED UNDER OTHER NAME: article.article_id~News_Article.Article_ID, article.content~News_Article.Article_Content, article.publishing_time~News_Article.Publish_Time, article.review_time~News_Article.Review_Time, article.submission_time~News_Article.Submission_Time, article.title~News_Article.Article_Title, editor.name~Editor.Editor_Name, publisher.name~Publisher.Publisher_Name, reporter.name~Reporter.Reporter_Name
ERRORS:
  67552f0a13602ec03b41a7ff#0 T Article_Reporter_Table(Article_ID, Reporter_ID)
  67552f0a13602ec03b41a7ff#1 T Article_Editor_Table(Article_ID, Editor_ID)
  67552f0a13602ec03b41a7ff#2 T Article_Publisher_Table(Article_ID, Publisher_ID)
  67552f0a13602ec03b41a7ff#3 C Reporter.Email
  67552f0a13602ec03b41a7ff#4 C Reporter.Phone
  67552f0a13602ec03b41a7ff#5 C Editor.Email
  67552f0a13602ec03b41a7ff#6 C Editor.Phone
  67552f0a13602ec03b41a7ff#7 C Publisher.Email
  67552f0a13602ec03b41a7ff#8 C Publisher.Phone

## 20. 67552f0a13602ec03b41a85a

Business Requirements Description:
A weather forecasting system is used to store and manage weather forecast data for different cities. The system should record basic city information, including city name, longitude, latitude, country, population, and timezone. The system should also store daily weather forecast data for each city, including date, sunrise and sunset times, temperature at different times of the day, “feels like” temperature, atmospheric pressure, humidity, wind speed, wind direction, cloud cover, and precipitation probability. Additionally, the weather type should include a main description, detailed description, and icon.

GOLD:
  City(city_ID*, city_name, country, latitude, longitude, population, timezone)  PK(city_ID)
  Weather_Description(detailed_description, icon, main_description, weather_type_ID*)  PK(weather_type_ID)
  Weather_Forecast(afternoon_temperature, atmospheric_pressure, city_ID, cloud_cover, date, feels_like_temperature, forecast_ID*, humidity, morning_temperature, noon_temperature, precipitation_probability, sunrise_time, sunset_time, weather_type_ID, wind_direction, wind_speed)  PK(forecast_ID)  city_ID->City(city_ID); weather_type_ID->Weather_Description(weather_type_ID)
GEN:
  City(city_name*, longitude, latitude, country, population, timezone)  PK(city_name)
  Weather_Forecast(city_name*, date*, sunrise_time, sunset_time, temp_morning, temp_day, temp_evening, temp_night, feels_like_morning, feels_like_day, feels_like_evening, feels_like_night, pressure, humidity, wind_speed, wind_direction, cloud_cover, precipitation_probability, weather_main, weather_description, weather_icon)  PK(city_name,date)  city_name->City(city_name)
MATCHED UNDER OTHER NAME: Weather_Forecast.city_name~Weather_Forecast.city_ID, Weather_Forecast.feels_like_day~Weather_Forecast.feels_like_temperature, Weather_Forecast.pressure~Weather_Forecast.atmospheric_pressure, Weather_Forecast.temp_evening~Weather_Forecast.afternoon_temperature, Weather_Forecast.temp_morning~Weather_Forecast.morning_temperature, Weather_Forecast.weather_icon~Weather_Forecast.weather_type_ID
ERRORS:
  67552f0a13602ec03b41a85a#0 T Weather_Description(detailed_description, icon, main_description, weather_type_ID)
  67552f0a13602ec03b41a85a#1 C City.city_ID
  67552f0a13602ec03b41a85a#2 C Weather_Forecast.forecast_ID
  67552f0a13602ec03b41a85a#3 C Weather_Forecast.noon_temperature
  67552f0a13602ec03b41a85a#4 R rule gold forbids: PK City(city_name)
  67552f0a13602ec03b41a85a#5 R rule gold forbids: PK Weather_Forecast(city_name,date)
  67552f0a13602ec03b41a85a#6 R rule gold forbids: FK Weather_Forecast(city_name) -> City(city_name)

## 21. 67552f0b13602ec03b41aa5c

Business Requirements Description:
1.User Management:
Manage user information, including user roles (Student, Teacher, Laboratory Administrator, Experimental Center Director Administrator, System Administrator), username, password, phone number, and associated unit.
2.Experimental Equipment Management:
Enter and manage the basic information of laboratory equipment, such as equipment name, model, category, manufacturer, status (inactive, in use, active), and acquisition time.
Usage Records Management: Record the usage of equipment, including usage time, user, and purpose of use.
Course Association Management: Associate equipment with specific experimental courses for easier scheduling and management of the equipment.
3.Laboratory Consumables Management:
Consumables Management: Perform operations such as archiving, modifying, and querying consumables information. Manage the purchasing, storage, issuance, and return of consumables.
Record consumable name, category, inventory quantity, and status. Users can purchase consumables and record the purchase time.
4.Hazardous Chemicals Management:
Archive, modify, and query hazardous chemicals information. Manage the purchasing, storage, issuance, and return of hazardous chemicals to ensure safety.
Record chemical name, inventory quantity, issuance time, and status.
5.Experimental Course Management:
View and manage information for regular experimental courses, including course name, class time, and class location. Each course can have multiple students registered, and each course is assigned a corresponding teacher.

GOLD:
  User(Associated_Unit, Password, Phone_Number, Role, User_ID*, Username)  PK(User_ID)
  Experimental_Equipment(Acquisition_Time, Device_Category, Device_ID*, Device_Model, Device_Name, Manufacturer, Status)  PK(Device_ID)
  Experimental_Consumables(Category, Consumable_ID*, Consumable_Name, Inventory_Quantity, Status)  PK(Consumable_ID)
  Hazardous_Chemicals(Chemical_ID*, Chemical_Name, Inventory_Quantity, Issuance_Time, Status)  PK(Chemical_ID)
  Experimental_Course(Class_Location, Class_Time, Course_ID*, Course_Name, Participants, Teacher_ID)  PK(Course_ID)  Teacher_ID->User(User_ID)
  User_Usage_of_Equipment(Device_ID*, Usage_Purpose, Usage_Time*, User_ID*)  PK(Device_ID,User_ID,Usage_Time)  Device_ID->Experimental_Equipment(Device_ID); User_ID->User(User_ID)
  User_Purchase_Consumables(Consumable_ID*, Purchase_Time*, User_ID*)  PK(Consumable_ID,User_ID,Purchase_Time)  Consumable_ID->Experimental_Consumables(Consumable_ID); User_ID->User(User_ID)
  User_Purchase_Hazardous_Chemicals(Chemical_ID*, Purchase_Time*, User_ID*)  PK(Chemical_ID,User_ID,Purchase_Time)  Chemical_ID->Hazardous_Chemicals(Chemical_ID); User_ID->User(User_ID)
  User_Participation_in_Course(Course_ID*, Experimental_Course_Grade, Participation_Status, User_ID*)  PK(User_ID,Course_ID)  Course_ID->Experimental_Course(Course_ID); User_ID->User(User_ID)
GEN:
  users(user_id*, username, password, role, phone_number, unit)  PK(user_id)
  equipment(equipment_id*, name, model, category, manufacturer, status, acquisition_time)  PK(equipment_id)
  usage_records(record_id*, equipment_id, user_id, usage_time, purpose)  PK(record_id)  equipment_id->equipment(equipment_id); user_id->users(user_id)
  course_equipment(course_id*, equipment_id*)  PK(course_id,equipment_id)  course_id->courses(course_id); equipment_id->equipment(equipment_id)
  consumables(consumable_id*, name, category, inventory_quantity, status)  PK(consumable_id)
  consumable_purchases(purchase_id*, consumable_id, purchase_time)  PK(purchase_id)  consumable_id->consumables(consumable_id)
  hazardous_chemicals(chemical_id*, name, inventory_quantity, status)  PK(chemical_id)
  chemical_issuances(issuance_id*, chemical_id, issuance_time)  PK(issuance_id)  chemical_id->hazardous_chemicals(chemical_id)
  courses(course_id*, name, class_time, location, teacher_id)  PK(course_id)  teacher_id->users(user_id)
  course_registrations(course_id*, student_id*)  PK(course_id,student_id)  course_id->courses(course_id); student_id->users(user_id)
MATCHED UNDER OTHER NAME: consumable_purchases.consumable_id~User_Purchase_Consumables.Consumable_ID, consumable_purchases.purchase_id~User_Purchase_Consumables.User_ID, consumable_purchases.purchase_time~User_Purchase_Consumables.Purchase_Time, consumables.category~Experimental_Consumables.Category, consumables.consumable_id~Experimental_Consumables.Consumable_ID, consumables.inventory_quantity~Experimental_Consumables.Inventory_Quantity, consumables.name~Experimental_Consumables.Consumable_Name, consumables.status~Experimental_Consumables.Status, course_registrations.course_id~User_Purchase_Hazardous_Chemicals.Chemical_ID, course_registrations.student_id~User_Purchase_Hazardous_Chemicals.User_ID, courses.class_time~Experimental_Course.Class_Time, courses.course_id~Experimental_Course.Course_ID, courses.location~Experimental_Course.Class_Location, courses.name~Experimental_Course.Course_Name, courses.teacher_id~Experimental_Course.Teacher_ID, equipment.acquisition_time~Experimental_Equipment.Acquisition_Time, equipment.category~Experimental_Equipment.Device_Category, equipment.equipment_id~Experimental_Equipment.Device_ID, equipment.manufacturer~Experimental_Equipment.Manufacturer, equipment.model~Experimental_Equipment.Device_Model, equipment.name~Experimental_Equipment.Device_Name, equipment.status~Experimental_Equipment.Status, hazardous_chemicals.name~Hazardous_Chemicals.Chemical_Name, usage_records.equipment_id~User_Usage_of_Equipment.Device_ID, usage_records.purpose~User_Usage_of_Equipment.Usage_Purpose, usage_records.usage_time~User_Usage_of_Equipment.Usage_Time, usage_records.user_id~User_Usage_of_Equipment.User_ID, users.password~User.Password, users.phone_number~User.Phone_Number, users.role~User.Role, users.unit~User.Associated_Unit, users.user_id~User.User_ID, users.username~User.Username
ERRORS:
  67552f0b13602ec03b41aa5c#0 T User_Participation_in_Course(Course_ID, Experimental_Course_Grade, Participation_Status, User_ID)
  67552f0b13602ec03b41aa5c#1 C Hazardous_Chemicals.Issuance_Time
  67552f0b13602ec03b41aa5c#2 C Experimental_Course.Participants
  67552f0b13602ec03b41aa5c#3 C User_Purchase_Hazardous_Chemicals.Purchase_Time
  67552f0b13602ec03b41aa5c#4 R gold rule not enforced: PK usage_records(equipment_id,user_id,usage_time)
  67552f0b13602ec03b41aa5c#5 R gold rule not enforced: FK consumable_purchases(purchase_id) -> users(user_id)
  67552f0b13602ec03b41aa5c#6 R gold rule not enforced: FK course_registrations(course_id) -> hazardous_chemicals(chemical_id)
  67552f0b13602ec03b41aa5c#7 R rule gold forbids: PK consumable_purchases(purchase_id)
  67552f0b13602ec03b41aa5c#8 R rule gold forbids: PK course_registrations(course_id,student_id)
  67552f0b13602ec03b41aa5c#9 R rule gold forbids: FK course_registrations(course_id) -> courses(course_id)

## 22. 67552f0a13602ec03b41a7bb

Restaurants purchase ingredients from multiple suppliers. Each supplier has a name, contact information, and address. Ingredients have a name, specification, and price. Each purchase must record supplier information, ingredient information, purchase quantity, purchase date, and purchase amount.

GOLD:
  Supplier(Address, Contact_Information, Name, Supplier_ID*)  PK(Supplier_ID)
  Ingredient(Ingredient_ID*, Ingredient_Name, Ingredient_Specification, Price)  PK(Ingredient_ID)
  Purchase_Record(Ingredient_ID*, Purchase_Amount, Purchase_Date, Purchase_ID, Purchase_Quantity, Supplier_ID*)  PK(Supplier_ID,Ingredient_ID)  Ingredient_ID->Ingredient(Ingredient_ID); Supplier_ID->Supplier(Supplier_ID)
GEN:
  Supplier(supplier_id*, name, contact_info, address)  PK(supplier_id)
  Ingredient(ingredient_id*, name, specification, price)  PK(ingredient_id)
  Purchase(supplier_id*, ingredient_id*, quantity, purchase_date*, amount)  PK(supplier_id,ingredient_id,purchase_date)  supplier_id->Supplier(supplier_id); ingredient_id->Ingredient(ingredient_id)
MATCHED UNDER OTHER NAME: Ingredient.name~Ingredient.Ingredient_Name, Ingredient.specification~Ingredient.Ingredient_Specification, Purchase.amount~Purchase_Record.Purchase_Amount, Purchase.ingredient_id~Purchase_Record.Ingredient_ID, Purchase.purchase_date~Purchase_Record.Purchase_Date, Purchase.quantity~Purchase_Record.Purchase_Quantity, Purchase.supplier_id~Purchase_Record.Supplier_ID, Supplier.contact_info~Supplier.Contact_Information
ERRORS:
  67552f0a13602ec03b41a7bb#0 C Purchase_Record.Purchase_ID
  67552f0a13602ec03b41a7bb#1 R gold rule not enforced: PK Purchase(supplier_id,ingredient_id)
  67552f0a13602ec03b41a7bb#2 R rule gold forbids: PK Purchase(supplier_id,ingredient_id,purchase_date)

## 23. 67552f0b13602ec03b41aacf

System name: Community property fee management system

Demand function description:
1. Owner management:
Add owner record: record the basic information of the owner, including owner number, name, room number, house area, work unit, contact number, etc.
Query owner information: query the owner's information according to the room number.

2. Department management:
Add department record: record the basic information of the department, including department number, department name, department head, department phone number, etc.
Query department information: query department information according to department number.

3. Employee management:
Add employee record: record the basic information of employees, including employee number, name, date of birth, gender, address, contact number, department number, position and password, etc.
Query employee information: query employee information according to employee number.
Permission management: employees can have different permissions according to their positions. Employees with the position of "Manager" can change the information of employees in this department, and employees with the position of "Charge" can only perform charging operations.

4. Charge management:
Record charge information: including room number, owner number, charge date, charge type, quantity, charge amount, employee number, etc.
Generate charge slip: Generate charge slip based on charge information and record charge status.

GOLD:
  Owner_Table(Contact_Number, Employer, House_Area, Name, Owner_ID*, Room_Number)  PK(Owner_ID)
  Department_Table(Department_Head, Department_ID*, Department_Name, Department_Phone)  PK(Department_ID)
  Employee_Table(Address, Contact_Number, Date_of_Birth, Department_ID, Employee_ID*, Gender, Name, Password, Position)  PK(Employee_ID)  Department_ID->Department_Table(Department_ID)
  Charge_Table(Charge_Amount, Charge_Date*, Charge_Type, Employee_ID, Owner_ID*, Quantity, Room_Number*)  PK(Room_Number,Owner_ID,Charge_Date)  Employee_ID->Employee_Table(Employee_ID); Owner_ID->Owner_Table(Owner_ID)
GEN:
  owner(owner_number*, name, room_number, house_area, work_unit, contact_number)  PK(owner_number); UQ(room_number)
  department(department_number*, department_name, department_head, department_phone)  PK(department_number)
  employee(employee_number*, name, date_of_birth, gender, address, contact_number, department_number, position, password)  PK(employee_number)  department_number->department(department_number)
  charge_record(room_number*, owner_number*, charge_date*, charge_type*, quantity, charge_amount, employee_number, charge_status)  PK(room_number,owner_number,charge_date,charge_type)  employee_number->employee(employee_number)
MATCHED UNDER OTHER NAME: charge_record.charge_amount~Charge_Table.Charge_Amount, charge_record.charge_date~Charge_Table.Charge_Date, charge_record.charge_type~Charge_Table.Charge_Type, charge_record.employee_number~Charge_Table.Employee_ID, charge_record.owner_number~Charge_Table.Owner_ID, charge_record.quantity~Charge_Table.Quantity, charge_record.room_number~Charge_Table.Room_Number, department.department_head~Department_Table.Department_Head, department.department_name~Department_Table.Department_Name, department.department_number~Department_Table.Department_ID, department.department_phone~Department_Table.Department_Phone, employee.address~Employee_Table.Address, employee.contact_number~Employee_Table.Contact_Number, employee.date_of_birth~Employee_Table.Date_of_Birth, employee.department_number~Employee_Table.Department_ID, employee.employee_number~Employee_Table.Employee_ID, employee.gender~Employee_Table.Gender, employee.name~Employee_Table.Name, employee.password~Employee_Table.Password, employee.position~Employee_Table.Position, owner.contact_number~Owner_Table.Contact_Number, owner.house_area~Owner_Table.House_Area, owner.name~Owner_Table.Name, owner.owner_number~Owner_Table.Owner_ID, owner.room_number~Owner_Table.Room_Number
ERRORS:
  67552f0b13602ec03b41aacf#0 C Owner_Table.Employer
  67552f0b13602ec03b41aacf#1 R gold rule not enforced: PK charge_record(room_number,owner_number,charge_date)
  67552f0b13602ec03b41aacf#2 R gold rule not enforced: FK charge_record(owner_number) -> owner(owner_number)
  67552f0b13602ec03b41aacf#3 R rule gold forbids: UQ owner(room_number)
  67552f0b13602ec03b41aacf#4 R rule gold forbids: PK charge_record(room_number,owner_number,charge_date,charge_type)

## 24. 67552f0a13602ec03b41a7b5

The business requirements for a forest product processing management system are described as follows: This system is mainly used for managing the production operations of forest product processing factories. For workshop management, the system needs to record each workshop's ID, name and address information. Each workshop is equipped with multiple workers, whose information includes worker ID, name and contact number. In their daily work, workers need to record detailed processing information, including raw materials used, processing time, specific product name, production quantity and product quality rating. The system also needs to manage the inventory of raw materials for each workshop, recording the name and real-time inventory quantity of various raw materials. For production quality management, the system will automatically calculate production performance metrics for each workshop based on workers' processing records, including monthly total processing volume, product qualification rate and other assessment indicators. Managers can use this data to understand production status in real time and make adjustments to production planning and quality control.

GOLD:
  Worker(Contact_number, Name, Worker_ID*)  PK(Worker_ID)
  Workshop(Workshop_ID*, Workshop_address, Workshop_name)  PK(Workshop_ID)
  Raw_material(Raw_material_ID*, Raw_material_name)  PK(Raw_material_ID)
  Product(Product_ID*, Product_name)  PK(Product_ID)
  Workshop_raw_material_management(Inventory_quantity, Raw_material_ID*, Workshop_ID*)  PK(Workshop_ID,Raw_material_ID)  Raw_material_ID->Raw_material(Raw_material_ID); Workshop_ID->Workshop(Workshop_ID)
  Product_processing_task(Processing_task_ID*, Processing_time, Product_ID, Product_quality_rating, Production_quantity)  PK(Processing_task_ID)  Product_ID->Product(Product_ID)
  Worker_processing_product(Processing_task_ID*, Worker_ID*)  PK(Processing_task_ID,Worker_ID)  Processing_task_ID->Product_processing_task(Processing_task_ID); Worker_ID->Worker(Worker_ID)
  Raw_materials_involved_in_product_processing(Processing_task_ID*, Raw_material_ID*)  PK(Processing_task_ID,Raw_material_ID)  Processing_task_ID->Product_processing_task(Processing_task_ID); Raw_material_ID->Raw_material(Raw_material_ID)
GEN:
  Workshop(workshop_id*, name, address)  PK(workshop_id)
  Worker(worker_id*, name, contact_number, workshop_id)  PK(worker_id)  workshop_id->Workshop(workshop_id)
  ProcessingRecord(worker_id*, raw_material*, processing_time*, product_name*, production_quantity, quality_rating)  PK(worker_id,processing_time,raw_material,product_name)  worker_id->Worker(worker_id)
  Inventory(workshop_id*, raw_material_name*, quantity)  PK(workshop_id,raw_material_name)  workshop_id->Workshop(workshop_id)
  WorkshopPerformance(workshop_id*, month*, total_volume, qualification_rate)  PK(workshop_id,month)  workshop_id->Workshop(workshop_id)
MATCHED UNDER OTHER NAME: Inventory.quantity~Workshop_raw_material_management.Inventory_quantity, Inventory.raw_material_name~Workshop_raw_material_management.Raw_material_ID, Inventory.workshop_id~Workshop_raw_material_management.Workshop_ID, ProcessingRecord.processing_time~Product_processing_task.Processing_time, ProcessingRecord.product_name~Product_processing_task.Product_ID, ProcessingRecord.production_quantity~Product_processing_task.Production_quantity, ProcessingRecord.quality_rating~Product_processing_task.Product_quality_rating, ProcessingRecord.worker_id~Product_processing_task.Processing_task_ID, Workshop.address~Workshop.Workshop_address, Workshop.name~Workshop.Workshop_name
ERRORS:
  67552f0a13602ec03b41a7b5#0 T Raw_material(Raw_material_ID, Raw_material_name)
  67552f0a13602ec03b41a7b5#1 T Product(Product_ID, Product_name)
  67552f0a13602ec03b41a7b5#2 T Worker_processing_product(Processing_task_ID, Worker_ID)
  67552f0a13602ec03b41a7b5#3 T Raw_materials_involved_in_product_processing(Processing_task_ID, Raw_material_ID)
  67552f0a13602ec03b41a7b5#4 R gold rule not enforced: PK ProcessingRecord(worker_id)
  67552f0a13602ec03b41a7b5#5 R rule gold forbids: FK ProcessingRecord(worker_id) -> Worker(worker_id)

## 25. 67552f0b13602ec03b41ab4d

The company produces chess pieces for various chess games. Each chessboard represents a production line or batch for a specific chess game, with a chessboard ID and chessboard name. Each chessboard contains multiple chess pieces, each with color and position information.
The company performs quality inspection on each chess piece, recording the inspection time and result. If the inspection fails, the defect type is recorded and a quality alert is generated.
Additionally, the company uses quality inspection models to predict and evaluate the quality status during the production process, recording the model running time and results.

GOLD:
  Chessboard(Chessboard_ID*, Chessboard_Name)  PK(Chessboard_ID)
  Quality_Inspection_Model(Model_ID*, Model_Result, Running_Time)  PK(Model_ID)
  Chess_Piece(Belonging_Chessboard, Chess_Piece_ID*, Color, Position)  PK(Chess_Piece_ID)  Belonging_Chessboard->Chessboard(Chessboard_ID)
  Quality_Inspection(Chess_Piece_ID, Inspection_ID*, Inspection_Result, Inspection_Time)  PK(Inspection_ID)  Chess_Piece_ID->Chess_Piece(Chess_Piece_ID)
  Quality_Alert(Alert_ID*, Defect_Type, Inspection_ID)  PK(Alert_ID)  Inspection_ID->Quality_Inspection(Inspection_ID)
GEN:
  chessboard(chessboard_id*, chessboard_name)  PK(chessboard_id)
  chess_piece(chessboard_id*, piece_id*, color, position)  PK(chessboard_id,piece_id)  chessboard_id->chessboard(chessboard_id)
  inspection(chessboard_id*, piece_id*, inspection_time*, result, defect_type)  PK(chessboard_id,piece_id,inspection_time)  chessboard_id,piece_id->chess_piece(chessboard_id,piece_id)
  quality_alert(chessboard_id*, piece_id*, alert_time*)  PK(chessboard_id,piece_id,alert_time)  chessboard_id,piece_id->chess_piece(chessboard_id,piece_id)
  model_run(model_id*, run_time*, result)  PK(model_id,run_time)
MATCHED UNDER OTHER NAME: chess_piece.chessboard_id~Chess_Piece.Belonging_Chessboard, chess_piece.piece_id~Chess_Piece.Chess_Piece_ID, inspection.inspection_time~Quality_Inspection.Inspection_Time, inspection.piece_id~Quality_Inspection.Chess_Piece_ID, inspection.result~Quality_Inspection.Inspection_Result, model_run.model_id~Quality_Inspection_Model.Model_ID, model_run.result~Quality_Inspection_Model.Model_Result, model_run.run_time~Quality_Inspection_Model.Running_Time, quality_alert.alert_time~Quality_Alert.Alert_ID, quality_alert.piece_id~Quality_Alert.Inspection_ID
ERRORS:
  67552f0b13602ec03b41ab4d#0 C Quality_Inspection.Inspection_ID
  67552f0b13602ec03b41ab4d#1 C Quality_Alert.Defect_Type
  67552f0b13602ec03b41ab4d#2 R gold rule not enforced: PK model_run(model_id)
  67552f0b13602ec03b41ab4d#3 R gold rule not enforced: PK chess_piece(piece_id)
  67552f0b13602ec03b41ab4d#4 R gold rule not enforced: PK quality_alert(alert_time)
  67552f0b13602ec03b41ab4d#5 R gold rule not enforced: FK inspection(piece_id) -> chess_piece(piece_id)
  67552f0b13602ec03b41ab4d#6 R rule gold forbids: PK model_run(model_id,run_time)

## 26. 67552f0a13602ec03b41a847

The insurance company has multiple insurance agents, each with a unique Agent ID, Name, Hire Date, and Contact Phone Number. An agent can handle insurance business for multiple customers. Each customer has a Customer ID, Name, ID Card Number, and Contact Phone Number. Each insurance policy has a unique Policy Number, Insurance Type (Life, Health, Property), Insured Amount, Insurance Term, and Premium. Each premium payment requires recording the Payment Amount, Payment Time, and Payment Method. In addition, the insurance company needs to keep track of each customer's Claim Records.

GOLD:
  Insurance_Agent(Agent_ID*, Contact_Phone_Number, Hire_Date, Name)  PK(Agent_ID)
  Customer(Contact_Phone_Number, Customer_ID*, ID_Card_Number, Name)  PK(Customer_ID)
  Payment_Record(Payment_Amount, Payment_Method, Payment_Time*, Policy_ID*)  PK(Payment_Time,Policy_ID)  Policy_ID->Payment_Record(Policy_ID)
  Insurance_Policy(Agent_ID, Customer_ID, Insurance_Term, Insurance_Type, Insured_Amount, Policy_ID*, Premium)  PK(Policy_ID)  Agent_ID->Insurance_Agent(Agent_ID); Customer_ID->Customer(Customer_ID)
  Claim_Record(Claim_Amount, Claim_Time*, Policy_ID*)  PK(Policy_ID,Claim_Time)  Policy_ID->Payment_Record(Policy_ID)
GEN:
  Agent(agent_id*, name, hire_date, contact_phone_number)  PK(agent_id)
  Customer(customer_id*, name, id_card_number, contact_phone_number)  PK(customer_id)
  Policy(policy_number*, insurance_type, insured_amount, insurance_term, premium, agent_id, customer_id)  PK(policy_number)  agent_id->Agent(agent_id); customer_id->Customer(customer_id)
  Payment(policy_number*, payment_time*, payment_amount, payment_method)  PK(policy_number,payment_time)  policy_number->Policy(policy_number)
  Claim(policy_number*, claim_time*, claim_description)  PK(policy_number,claim_time)  policy_number->Policy(policy_number)
MATCHED UNDER OTHER NAME: Agent.agent_id~Insurance_Agent.Agent_ID, Agent.contact_phone_number~Insurance_Agent.Contact_Phone_Number, Agent.hire_date~Insurance_Agent.Hire_Date, Agent.name~Insurance_Agent.Name, Claim.claim_description~Claim_Record.Claim_Amount, Claim.claim_time~Claim_Record.Claim_Time, Claim.policy_number~Claim_Record.Policy_ID, Payment.payment_amount~Payment_Record.Payment_Amount, Payment.payment_method~Payment_Record.Payment_Method, Payment.payment_time~Payment_Record.Payment_Time, Payment.policy_number~Payment_Record.Policy_ID, Policy.agent_id~Insurance_Policy.Agent_ID, Policy.customer_id~Insurance_Policy.Customer_ID, Policy.insurance_term~Insurance_Policy.Insurance_Term, Policy.insurance_type~Insurance_Policy.Insurance_Type, Policy.insured_amount~Insurance_Policy.Insured_Amount, Policy.policy_number~Insurance_Policy.Policy_ID, Policy.premium~Insurance_Policy.Premium
ERRORS:
  67552f0a13602ec03b41a847#0 R gold rule not enforced: FK Claim(policy_number) -> Payment(policy_number)
  67552f0a13602ec03b41a847#1 R rule gold forbids: FK Payment(policy_number) -> Policy(policy_number)
  67552f0a13602ec03b41a847#2 R rule gold forbids: FK Claim(policy_number) -> Policy(policy_number)

## 27. 67552f0a13602ec03b41a8f8

Business Requirements Description:
This database is used for managing and storing multi-language resources, such as an internationalization (i18n) and localization (l10n) management platform. The main features of the system are:
1.Multi-Language Resource Management: Storing and managing multi-language resource files for different applications. It tracks each resource file’s ID, path, base name, language and region information, as well as its version.
2.Application Management: Managing different applications, including application ID and name.
3.Language and Region Information Management: Managing detailed information about languages and regions, including ISO codes and names. It supports multiple languages and regions to ensure the accuracy and completeness of resource files.
4.Resource Key-Value Pair Management: Managing keys and values within resource files. A resource key includes key ID, key name, and key version. A resource value includes value ID, value content, and version. A resource file can correspond to multiple resource keys, and each resource key can have multiple resource values.
5.Country Information Management: Managing country information, including country names and ISO codes, to further categorize and manage region-specific resource files.
This system is designed to manage multi-language resource files, handle the relationships between applications, languages, and regions, manage resource keys and values, and facilitate version control. It is mainly used to support the development and maintenance of multi-language applications.

GOLD:
  Language(ISO_code, language_ID*, language_name)  PK(language_ID)
  Country(ISO_code, country_ID*, country_name)  PK(country_ID)
  Application(application_ID*, application_name)  PK(application_ID)
  Region(ISO_code, country_ID, region_ID*, region_name)  PK(region_ID)  country_ID->Country(country_ID)
  Resource_File(application_ID, base_name, path, resource_file_ID*, version)  PK(resource_file_ID)  application_ID->Application(application_ID)
  Application_and_Language(application_ID*, language_ID*)  PK(application_ID,language_ID)  application_ID->Application(application_ID); language_ID->Language(language_ID)
  Language_and_Region(language_ID*, region_ID*)  PK(language_ID,region_ID)  language_ID->Language(language_ID); region_ID->Region(region_ID)
  Resource_Key(key_ID*, key_name, resource_file_ID, version)  PK(key_ID)  resource_file_ID->Resource_File(resource_file_ID)
  Resource_Value(key_ID, value_ID*, value_content, version)  PK(value_ID)  key_ID->Resource_Key(key_ID)
GEN:
  application(application_id*, application_name)  PK(application_id)
  language(language_iso_code*, language_name)  PK(language_iso_code)
  region(region_iso_code*, region_name)  PK(region_iso_code)
  country(country_iso_code*, country_name)  PK(country_iso_code)
  resource_file(file_id*, file_path, base_name, language_iso_code, region_iso_code, version, application_id)  PK(file_id)  language_iso_code->language(language_iso_code); region_iso_code->region(region_iso_code); application_id->application(application_id)
  resource_key(key_id*, key_name, key_version, file_id)  PK(key_id)  file_id->resource_file(file_id)
  resource_value(value_id*, value_content, value_version, key_id)  PK(value_id)  key_id->resource_key(key_id)
MATCHED UNDER OTHER NAME: country.country_iso_code~Country.ISO_code, language.language_iso_code~Language.ISO_code, region.region_iso_code~Region.ISO_code, resource_file.file_id~Resource_File.resource_file_ID, resource_file.file_path~Resource_File.path, resource_key.file_id~Resource_Key.resource_file_ID, resource_key.key_version~Resource_Key.version, resource_value.value_version~Resource_Value.version
ERRORS:
  67552f0a13602ec03b41a8f8#0 T Application_and_Language(application_ID, language_ID)
  67552f0a13602ec03b41a8f8#1 T Language_and_Region(language_ID, region_ID)
  67552f0a13602ec03b41a8f8#2 C Language.language_ID
  67552f0a13602ec03b41a8f8#3 C Country.country_ID
  67552f0a13602ec03b41a8f8#4 C Region.country_ID
  67552f0a13602ec03b41a8f8#5 C Region.region_ID
  67552f0a13602ec03b41a8f8#6 R rule gold forbids: PK language(language_iso_code)
  67552f0a13602ec03b41a8f8#7 R rule gold forbids: PK region(region_iso_code)
  67552f0a13602ec03b41a8f8#8 R rule gold forbids: PK country(country_iso_code)

## 28. 67552f0a13602ec03b41a82d

The laboratory reagent management department is responsible for managing multiple laboratory reagents, ensuring the accuracy and real-time updates of information such as inventory, usage status, and expiration dates. Each reagent is utilized by multiple laboratories to ensure an orderly distribution and usage process.

Reagent information includes Reagent ID, name, specifications, inventory quantity, and expiration date. Each laboratory has a unique Laboratory ID, name, person in charge, and location. To track the usage of reagents, it is necessary to record each instance of reagent usage, including Usage ID, Reagent ID, Laboratory ID, usage date, user, and usage quantity.

The system shall support querying reagent usage records and inventory status and shall be able to generate statistical reports based on reagents, laboratories, and usage dates, assisting management in timely monitoring of inventory information and reagent usage status. Additionally, the system shall provide alerts for impending reagent expiration to ensure laboratory experiments are not affected.

GOLD:
  Reagent(Expiration_Date, Inventory_Quantity, Reagent_ID*, Reagent_Name, Reagent_Specifications)  PK(Reagent_ID)
  Laboratory(Laboratory_ID*, Laboratory_Location, Laboratory_Name, Laboratory_Person_in_Charge_ID)  PK(Laboratory_ID)
  Personnel(Affiliated_Laboratory_ID, Age, Gender, Name, Personnel_ID*)  PK(Personnel_ID)  Affiliated_Laboratory_ID->Laboratory(Laboratory_ID)
  Reagent_Usage_Record(Reagent_ID*, Usage_Duration, Usage_Personnel_ID*, Usage_Quantity, Usage_Start_Time*)  PK(Reagent_ID,Usage_Personnel_ID,Usage_Start_Time)  Reagent_ID->Reagent(Reagent_ID); Usage_Personnel_ID->Personnel(Personnel_ID)
GEN:
  Reagent(reagent_id*, name, specifications, inventory_quantity, expiration_date)  PK(reagent_id)
  Laboratory(laboratory_id*, name, person_in_charge, location)  PK(laboratory_id)
  UsageRecord(usage_id*, reagent_id, laboratory_id, usage_date, user, usage_quantity)  PK(usage_id)  reagent_id->Reagent(reagent_id); laboratory_id->Laboratory(laboratory_id)
MATCHED UNDER OTHER NAME: Laboratory.location~Laboratory.Laboratory_Location, Laboratory.name~Laboratory.Laboratory_Name, Laboratory.person_in_charge~Laboratory.Laboratory_Person_in_Charge_ID, Reagent.name~Reagent.Reagent_Name, Reagent.specifications~Reagent.Reagent_Specifications, UsageRecord.reagent_id~Reagent_Usage_Record.Reagent_ID, UsageRecord.usage_date~Reagent_Usage_Record.Usage_Duration, UsageRecord.usage_id~Reagent_Usage_Record.Usage_Personnel_ID, UsageRecord.usage_quantity~Reagent_Usage_Record.Usage_Quantity
ERRORS:
  67552f0a13602ec03b41a82d#0 T Personnel(Affiliated_Laboratory_ID, Age, Gender, Name, Personnel_ID)
  67552f0a13602ec03b41a82d#1 C Reagent_Usage_Record.Usage_Start_Time
  67552f0a13602ec03b41a82d#2 R rule gold forbids: PK UsageRecord(usage_id)

## 29. 67552f0b13602ec03b41aaa8

This is a group company business management system. For mall management, the system records basic information of each mall, including unique mall ID, mall name, address, and contact number. For department management, the system records basic information of each department, including unique department ID, department name, location distribution, and contact number. Each mall can contain multiple departments. For employee management, the system records basic information of each employee, including unique employee ID, name, position, phone number, and salary. Each employee can only belong to one department. For manager management, each department has one manager.

GOLD:
  Mall(Address, Contact_number, Mall_ID*, Mall_name)  PK(Mall_ID)
  Department(Contact_number, Department_ID*, Department_name, Location_distribution, Mall_ID, Manager_employee_ID)  PK(Department_ID)  Mall_ID->Mall(Mall_ID); Manager_employee_ID->Employee(Employee_ID)
  Employee(Department_ID*, Employee_ID*, Name, Phone_number, Position, Salary)  PK(Employee_ID,Department_ID)  Department_ID->Department(Department_ID)
GEN:
  mall(mall_id*, mall_name, address, contact_number)  PK(mall_id)
  department(department_id*, department_name, location_distribution, contact_number, mall_id)  PK(department_id)  mall_id->mall(mall_id)
  employee(employee_id*, name, position, phone_number, salary, department_id)  PK(employee_id)  department_id->department(department_id)
MATCHED UNDER OTHER NAME: none
ERRORS:
  67552f0b13602ec03b41aaa8#0 C Department.Manager_employee_ID
  67552f0b13602ec03b41aaa8#1 R rule gold forbids: PK employee(employee_id)

## 30. 67552f0a13602ec03b41a7f4

The business requirements description for the analysis and management of real estate sales data are as follows:  
It is necessary to store basic information about properties, such as property ID, address, area, sale price, and sale date. Additionally, details of various analysis reports need to be recorded, including report ID, report date, report type, and analysis results.

GOLD:
  Property_Table(Address, Area, Property_ID*, Sale_Date, Sale_Price)  PK(Property_ID)
  Analysis_Report_Table(Analysis_Results, Property_ID, Report_Date, Report_ID*, Report_Type)  PK(Report_ID)  Property_ID->Property_Table(Property_ID)
GEN:
  properties(property_id*, address, area, sale_price, sale_date)  PK(property_id)
  reports(report_id*, report_date, report_type, analysis_results)  PK(report_id)
MATCHED UNDER OTHER NAME: properties.address~Property_Table.Address, properties.area~Property_Table.Area, properties.property_id~Property_Table.Property_ID, properties.sale_date~Property_Table.Sale_Date, properties.sale_price~Property_Table.Sale_Price, reports.analysis_results~Analysis_Report_Table.Analysis_Results, reports.report_date~Analysis_Report_Table.Report_Date, reports.report_id~Analysis_Report_Table.Report_ID, reports.report_type~Analysis_Report_Table.Report_Type
ERRORS:
  67552f0a13602ec03b41a7f4#0 C Analysis_Report_Table.Property_ID

## 31. 67552f0a13602ec03b41a801

The broadcasting station requires management of multiple programs, each with multiple hosts and time slots. The system needs to record the name, type, and broadcast time of each program, as well as the information of the hosts and the arrangement of the time slots.

GOLD:
  Program(Program_ID*, Program_Name, Program_Type)  PK(Program_ID)
  Host(Contact_Information, Host_ID*, Name)  PK(Host_ID)
  Host_Program_Assignment(Host_ID*, Program_ID*, Time_Slot*)  PK(Host_ID,Program_ID,Time_Slot)  Host_ID->Host(Host_ID); Program_ID->Program(Program_ID)
GEN:
  Program(program_id*, name, type)  PK(program_id)
  Host(host_id*, name)  PK(host_id)
  TimeSlot(slot_id*, start_time, end_time)  PK(slot_id)
  ProgramHost(program_id*, host_id*)  PK(program_id,host_id)  program_id->Program(program_id); host_id->Host(host_id)
  ProgramSlot(program_id*, slot_id*)  PK(program_id,slot_id)  program_id->Program(program_id); slot_id->TimeSlot(slot_id)
MATCHED UNDER OTHER NAME: Program.name~Program.Program_Name, Program.type~Program.Program_Type, ProgramHost.host_id~Host_Program_Assignment.Host_ID, ProgramHost.program_id~Host_Program_Assignment.Program_ID
ERRORS:
  67552f0a13602ec03b41a801#0 C Host.Contact_Information
  67552f0a13602ec03b41a801#1 C Host_Program_Assignment.Time_Slot
  67552f0a13602ec03b41a801#2 R rule gold forbids: PK ProgramHost(program_id,host_id)

## 32. 67552f0a13602ec03b41a8b5

The following is the database requirements analysis for the customer order management system: The system involves the management of customers, orders, order items, and quotations, including the roles of users in customer order creation and quotation.

First, there is the customer (Customer ID, Creation Time, Update Time, Deletion Time, Email, Name) entity, which records the detailed information of the customer. Customer ID serves as the Primary key, while Email and Name serve as the basic contact information of the customer. The customer table ensures that each customer's record is complete, including the creation, update, and deletion times of the customer.

The order (Order ID, Creation Time, Update Time, Deletion Time, Order Description, Delivery Date, Invoice Number, Currency Type, Order Number, Creator User ID, Customer ID) entity records the detailed information of the order. Each order is identified by the Order ID as the Primary key, and the Creator User ID and Customer ID are associated with the user table and customer table, ensuring the relationship between the order creator and the customer. The order table also records important information such as the delivery date and invoice number of the order.

The order item (Order Item ID, Creation Time, Update Time, Deletion Time, Description, Quantity, Unit, Unit Price, Order ID) entity records the specific items under each order, and each order can contain multiple order items. The order item is associated with the order table through a Foreign key, ensuring that each order item belongs to a specific order.

The user (User ID, Creation Time, Update Time, Deletion Time, Email, Username, Password) entity records all user information in the system, including the basic information and authentication information of the user. The user table is the creator of orders and quotations, managing the interaction between customers and orders.

In addition, the user creates orders for customers (Order ID, Customer ID) relationship table represents the many-to-many relationship between users and customers. A user can create multiple orders for a customer, and each customer can also have orders created by multiple users.

The order items of an order (Order Item ID, Order ID) relationship table is used to record the multiple order items contained in each order, ensuring that each order item is associated with a specific order in the order table.

The user quotes for customers (Quotation ID, Customer ID) relationship table records the quotation information provided by users to customers, representing the many-to-many relationship between users and customers.

These designs ensure that the system can effectively manage the relationships between customers, orders, order items, and quotations, and support the role of users in the order creation and quotation process.


GOLD:
  Customer(Creation_Time, Customer_ID*, Deletion_Time, Email, Name, Update_Time)  PK(Customer_ID)
  User(Creation_Time, Deletion_Time, Email, Password, Update_Time, User_ID*, Username)  PK(User_ID)
  Order(Creation_Time, Creator_User_ID, Currency_Type, Customer_ID, Deletion_Time, Delivery_Date, Invoice_Number, Order_Description, Order_ID*, Order_Number, Update_Time)  PK(Order_ID)  Creator_User_ID->User(User_ID); Customer_ID->Customer(Customer_ID)
  Quotation(Creation_Time, Creator_User_ID, Customer_ID, Deletion_Time, Description, Quotation_ID*, Quotation_Number, Update_Time)  PK(Quotation_ID)  Creator_User_ID->User(User_ID); Customer_ID->Customer(Customer_ID)
  Order_Item(Creation_Time, Deletion_Time, Description, Order_ID, Order_Item_ID*, Quantity, Unit, Unit_Price, Update_Time)  PK(Order_Item_ID)  Order_ID->Order(Order_ID)
GEN:
  customer(customer_id*, creation_time, update_time, deletion_time, email, name)  PK(customer_id)
  order(order_id*, creation_time, update_time, deletion_time, order_description, delivery_date, invoice_number, currency_type, order_number, creator_user_id, customer_id)  PK(order_id)  creator_user_id->user(user_id); customer_id->customer(customer_id)
  order_item(order_item_id*, creation_time, update_time, deletion_time, description, quantity, unit, unit_price, order_id)  PK(order_item_id)  order_id->order(order_id)
  user(user_id*, creation_time, update_time, deletion_time, email, username, password)  PK(user_id)
  user_customer_order(order_id*, customer_id*)  PK(order_id,customer_id)  order_id->order(order_id); customer_id->customer(customer_id)
  order_item_order(order_item_id*, order_id*)  PK(order_item_id,order_id)  order_item_id->order_item(order_item_id); order_id->order(order_id)
  user_customer_quotation(quotation_id*, customer_id*)  PK(quotation_id,customer_id)  customer_id->customer(customer_id)
MATCHED UNDER OTHER NAME: user_customer_quotation.customer_id~Quotation.Customer_ID, user_customer_quotation.quotation_id~Quotation.Quotation_ID
ERRORS:
  67552f0a13602ec03b41a8b5#0 C Quotation.Creation_Time
  67552f0a13602ec03b41a8b5#1 C Quotation.Creator_User_ID
  67552f0a13602ec03b41a8b5#2 C Quotation.Deletion_Time
  67552f0a13602ec03b41a8b5#3 C Quotation.Description
  67552f0a13602ec03b41a8b5#4 C Quotation.Quotation_Number
  67552f0a13602ec03b41a8b5#5 C Quotation.Update_Time
  67552f0a13602ec03b41a8b5#6 R gold rule not enforced: PK user_customer_quotation(quotation_id)

## 33. 67552f0a13602ec03b41a961

A blog management system manages blog posts and their related comments. Each post has a unique identifier, title, summary, author, body content, and creation time.
Users can create, edit, and delete posts, with user information including User ID, name, and email address.
The comment feature allows users to post comments below articles, with comment information including User ID, comment content, and creation time.   
Record user activities on posts, including the type of operation (create, edit, and delete posts) and timestamp.

GOLD:
  User(Email_Address, Name, User_ID*)  PK(User_ID)
  Article(Article_ID*, Author_ID, Body_Content, Creation_Time, Summary, Title)  PK(Article_ID)  Author_ID->User(User_ID)
  Comment(Article_ID*, Comment_Content, Creation_Time*, User_ID*)  PK(User_ID,Article_ID,Creation_Time)  Article_ID->Article(Article_ID); User_ID->User(User_ID)
  Operation_Record(Article_ID*, Operation_Type, Timestamp*)  PK(Article_ID,Timestamp)  Article_ID->Article(Article_ID)
  User_Manage_Article(Article_ID*, User_ID*)  PK(User_ID,Article_ID)  Article_ID->Article(Article_ID); User_ID->User(User_ID)
GEN:
  users(user_id*, name, email)  PK(user_id)
  posts(post_id*, title, summary, author, body_content, creation_time)  PK(post_id)
  comments(user_id*, post_id*, comment_content, creation_time*)  PK(user_id,post_id,creation_time)  user_id->users(user_id); post_id->posts(post_id)
  user_activities(user_id*, post_id*, operation_type, timestamp*)  PK(user_id,post_id,timestamp)  user_id->users(user_id); post_id->posts(post_id)
MATCHED UNDER OTHER NAME: comments.comment_content~Comment.Comment_Content, comments.creation_time~Comment.Creation_Time, comments.post_id~Comment.Article_ID, comments.user_id~Comment.User_ID, posts.author~Article.Author_ID, posts.body_content~Article.Body_Content, posts.creation_time~Article.Creation_Time, posts.post_id~Article.Article_ID, posts.summary~Article.Summary, posts.title~Article.Title, user_activities.operation_type~Operation_Record.Operation_Type, user_activities.post_id~Operation_Record.Article_ID, user_activities.timestamp~Operation_Record.Timestamp, users.email~User.Email_Address, users.name~User.Name, users.user_id~User.User_ID
ERRORS:
  67552f0a13602ec03b41a961#0 T User_Manage_Article(Article_ID, User_ID)
  67552f0a13602ec03b41a961#1 R gold rule not enforced: PK user_activities(post_id,timestamp)
  67552f0a13602ec03b41a961#2 R gold rule not enforced: FK posts(author) -> users(user_id)

## 34. 67552f0a13602ec03b41a9f6

Business Requirement Description:
The online job recruitment system mainly serves three types of users: job seekers, companies, and administrators. The system provides the following functionalities:
1.User Information Management: Each registered user has a unique user ID, username, password, email, avatar, nickname, registration time, and role.
2.Company Information Management: Each company includes basic information such as company ID, company name, company address, company profile, and contact information.
3.Job Information Management: Companies can post job openings or save matching resumes from users. Users can view detailed job information and submit resumes to the company. Job information includes job ID, title, content, requirements, job category, salary, education level, and work location.
4.Conversation Management: Users can communicate via conversations. Conversation details include conversation ID, message content, and send time.
5.Message Board Management: Users can update the message board with new content. The message board includes message ID, message content, and message time.

GOLD:
  User(Avatar, Email, Nickname, Password, Registration_Time, Role, User_ID*, Username)  PK(User_ID)
  Company(Company_Address, Company_ID*, Company_Name, Company_Profile, Contact_Info)  PK(Company_ID)
  Conversation(Conversation_ID*, Message_Content, Receiver_User_ID, Send_Time, Sender_User_ID)  PK(Conversation_ID)  Receiver_User_ID->User(User_ID); Sender_User_ID->User(User_ID)
  Message_Board(Message_Content, Message_ID*, Message_Time, User_ID)  PK(Message_ID)  User_ID->User(User_ID)
  Job_Info(Company_ID, Content, Education_Level, Job_Category, Job_Info_ID*, Requirements, Salary, Title, Work_Location)  PK(Job_Info_ID)  Company_ID->Company(Company_ID)
  User_and_Conversation(Conversation_ID*, Message_Content, Receiver_User_ID*, Send_Time, Sender_User_ID*)  PK(Conversation_ID,Receiver_User_ID,Sender_User_ID)  Conversation_ID->Conversation(Conversation_ID); Receiver_User_ID->User(User_ID); Sender_User_ID->User(User_ID)
  User_and_Message(Message_Content, Message_ID*, Message_Time, User_ID*)  PK(Message_ID,User_ID)  Message_ID->Message_Board(Message_ID); User_ID->User(User_ID)
  Resume_Submission(Job_Info_ID*, Submission_Time, User_ID*)  PK(User_ID,Job_Info_ID)  Job_Info_ID->Job_Info(Job_Info_ID); User_ID->User(User_ID)
  Resume_Save(Job_Info_ID*, Save_Time, User_ID*)  PK(User_ID,Job_Info_ID)  Job_Info_ID->Job_Info(Job_Info_ID); User_ID->User(User_ID)
  Company_and_Job_Info(Company_ID*, Content, Education_Level, Job_Category, Job_Info_ID*, Requirements, Salary, Title, Work_Location)  PK(Job_Info_ID,Company_ID)  Company_ID->Company(Company_ID); Job_Info_ID->Job_Info(Job_Info_ID)
GEN:
  users(user_id*, username, password, email, avatar, nickname, registration_time, role)  PK(user_id)
  companies(company_id*, company_name, company_address, company_profile, contact_info)  PK(company_id)
  jobs(job_id*, title, content, requirements, job_category, salary, education_level, work_location, company_id)  PK(job_id)  company_id->companies(company_id)
  conversations(conversation_id*, sender_id, receiver_id, message_content, send_time)  PK(conversation_id)  sender_id->users(user_id); receiver_id->users(user_id)
  message_board(message_id*, user_id, message_content, message_time)  PK(message_id)  user_id->users(user_id)
MATCHED UNDER OTHER NAME: companies.company_address~Company.Company_Address, companies.company_id~Company.Company_ID, companies.company_name~Company.Company_Name, companies.company_profile~Company.Company_Profile, companies.contact_info~Company.Contact_Info, conversations.conversation_id~Conversation.Conversation_ID, conversations.message_content~Conversation.Message_Content, conversations.receiver_id~Conversation.Receiver_User_ID, conversations.send_time~Conversation.Send_Time, conversations.sender_id~Conversation.Sender_User_ID, jobs.company_id~Job_Info.Company_ID, jobs.content~Job_Info.Content, jobs.education_level~Job_Info.Education_Level, jobs.job_category~Job_Info.Job_Category, jobs.job_id~Job_Info.Job_Info_ID, jobs.requirements~Job_Info.Requirements, jobs.salary~Job_Info.Salary, jobs.title~Job_Info.Title, jobs.work_location~Job_Info.Work_Location, users.avatar~User.Avatar, users.email~User.Email, users.nickname~User.Nickname, users.password~User.Password, users.registration_time~User.Registration_Time, users.role~User.Role, users.user_id~User.User_ID, users.username~User.Username
ERRORS:
  67552f0a13602ec03b41a9f6#0 T User_and_Conversation(Conversation_ID, Message_Content, Receiver_User_ID, Send_Time, Sender_User_ID)
  67552f0a13602ec03b41a9f6#1 T User_and_Message(Message_Content, Message_ID, Message_Time, User_ID)
  67552f0a13602ec03b41a9f6#2 T Resume_Submission(Job_Info_ID, Submission_Time, User_ID)
  67552f0a13602ec03b41a9f6#3 T Resume_Save(Job_Info_ID, Save_Time, User_ID)
  67552f0a13602ec03b41a9f6#4 T Company_and_Job_Info(Company_ID, Content, Education_Level, Job_Category, Job_Info_ID, Requirements, Salary, Title, Work_Location)

## 35. 67552f0a13602ec03b41a8a4

A company's workflow management system is as follows:
The system contains multiple organizations, and each organization can initiate multiple processes.
Process information includes Process ID, Parent Process ID (can be null), Organization ID, Process Type, Log Information, Resource ID, Status, Start Time, and End Time.
Each process may generate multiple events. Event information includes Event ID, Process ID, Event Type, Log Information, Status, and Timestamp.     
The system needs to record detailed information for each process and its related events to track the execution of workflows.

GOLD:
  Organization(Organization_ID*, Organization_Name)  PK(Organization_ID)
  Process(End_Time, Log_Information, Organization_ID, Parent_Process_ID, Process_ID*, Process_Type, Resource_ID, Start_Time, Status)  PK(Process_ID)  Organization_ID->Organization(Organization_ID); Parent_Process_ID->Process(Process_ID)
  Event(Event_ID*, Event_Type, Log_Information, Process_ID, Status, Timestamp)  PK(Event_ID)  Process_ID->Process(Process_ID)
GEN:
  organization(organization_id*)  PK(organization_id)
  process(process_id*, parent_process_id, organization_id, process_type, log_information, resource_id, status, start_time, end_time)  PK(process_id)  parent_process_id->process(process_id); organization_id->organization(organization_id)
  event(event_id*, process_id, event_type, log_information, status, timestamp)  PK(event_id)  process_id->process(process_id)
MATCHED UNDER OTHER NAME: none
ERRORS:
  67552f0a13602ec03b41a8a4#0 C Organization.Organization_Name

## 36. 67552f0a13602ec03b41a962

Requirement Description:
A financial management system for managing invoices. The main functions include managing invoice information, such as creating, updating, and querying invoices. Invoice information includes Invoice ID, Invoice Date, Due Date, Total Amount, Status, Notes, Payment Date, Payment Amount, MIME Type of the Electronic Version, and Content of the Electronic Version. It also associates with customer information to track which customer each invoice belongs to. Additionally, it associates with terms information to manage different payment terms for invoices.
Managing customer information, where each customer has a unique Customer ID, Customer Name, Customer Address, Contact Person, and Contact Information.
Managing terms information, including Term ID, Term Description, Payment Days, and Interest Rate.

GOLD:
  Customer(Contact_Information, Contact_Person, Customer_Address, Customer_ID*, Customer_Name)  PK(Customer_ID)
  Invoice(Customer_ID, Due_Date, Electronic_Version_Content, Electronic_Version_MIME_Type, Invoice_Date, Invoice_ID*, Notes, Payment_Amount, Payment_Date, Status, Total_Amount)  PK(Invoice_ID)  Customer_ID->Customer(Customer_ID)
  Terms(Interest_Rate, Invoice_ID, Payment_Days, Term_Description, Term_ID*)  PK(Term_ID)  Invoice_ID->Invoice(Invoice_ID)
  Invoice_and_Customer(Customer_ID*, Due_Date, Electronic_Version_Content, Electronic_Version_MIME_Type, Invoice_Date, Invoice_ID*, Notes, Payment_Amount, Payment_Date, Status, Total_Amount)  PK(Invoice_ID,Customer_ID)  Customer_ID->Customer(Customer_ID); Invoice_ID->Invoice(Invoice_ID)
  Invoice_and_Terms(Interest_Rate, Invoice_ID*, Payment_Days, Term_Description, Term_ID*)  PK(Term_ID,Invoice_ID)  Invoice_ID->Invoice(Invoice_ID); Term_ID->Terms(Term_ID)
GEN:
  Customer(Customer_ID*, Customer_Name, Customer_Address, Contact_Person, Contact_Information)  PK(Customer_ID)
  Term(Term_ID*, Term_Description, Payment_Days, Interest_Rate)  PK(Term_ID)
  Invoice(Invoice_ID*, Invoice_Date, Due_Date, Total_Amount, Status, Notes, Payment_Date, Payment_Amount, MIME_Type, Content, Customer_ID, Term_ID)  PK(Invoice_ID)  Customer_ID->Customer(Customer_ID); Term_ID->Term(Term_ID)
MATCHED UNDER OTHER NAME: Invoice.Content~Invoice.Electronic_Version_Content, Invoice.MIME_Type~Invoice.Electronic_Version_MIME_Type, Term.Interest_Rate~Terms.Interest_Rate, Term.Payment_Days~Terms.Payment_Days, Term.Term_Description~Terms.Term_Description, Term.Term_ID~Terms.Term_ID
ERRORS:
  67552f0a13602ec03b41a962#0 T Invoice_and_Customer(Customer_ID, Due_Date, Electronic_Version_Content, Electronic_Version_MIME_Type, Invoice_Date, Invoice_ID, Notes, Payment_Amount, Payment_Date, Status, Total_Amount)
  67552f0a13602ec03b41a962#1 T Invoice_and_Terms(Interest_Rate, Invoice_ID, Payment_Days, Term_Description, Term_ID)
  67552f0a13602ec03b41a962#2 C Terms.Invoice_ID

## 37. 67552f0a13602ec03b41aa07

The database is a software project management system primarily designed to manage the development process of software projects, task assignments for team members, code submissions, and project version management. The key tables involved in the system include: User Table, Project Table, Project Version Table, Task Table, Code Submission Table. Below is a brief description of the database function.

1.User Management:   
Records the basic information of each user in the system, who may be a project manager, developer, or tester.  
Fields: User ID, User Name, Password, Email, Phone, Role, Registration Time, Last Login Time

2.Project Management: 
Records the basic information of software development projects, each project has a responsible person and manages its current status.  
Fields: Project ID, Project Name, Project Introduction, Responsible Person ID, Creation Time, Project Status

3. Project Version Management:
Records the version information of each project, including version number, release date, etc. Each version is associated with a specific project.  
Fields: Version ID, Project ID, Version Name, Release Date, Version Description, Is Stable Version

4. Task Management:
Records the assignment and progress of tasks within the project; tasks are the work that developers need to complete. Each task has a start time, end time, and task status.  
Fields: Project ID, Assigned To User ID, Task Name, Task Status, Start Time, End Time, Task Description

5. Code Submission Management:  
Records the code information submitted by developers to the project, including submission time, submission description, code path, etc.  
Fields: User ID, Project ID, Submission Time, Submission Description, Code Path

GOLD:
  User(Email, Last_Login_Time, Password, Phone, Registration_Time, Role, User_ID*, User_Name)  PK(User_ID)
  Project(Creation_Time, Introduction, Name, Project_ID*, Project_Status, Responsible_Person_ID)  PK(Project_ID)
  Project_Version(Is_Stable_Version, Project_ID*, Release_Date, Version_Description, Version_ID*, Version_Name)  PK(Version_ID,Project_ID)
  Code_Submission(Code_Path, Project_ID*, Submission_Description, Submission_Time*, User_ID*)  PK(User_ID,Project_ID,Submission_Time)  Project_ID->Project(Project_ID); User_ID->User(User_ID)
  Task(Assigned_To_User_ID*, End_Time, Project_ID*, Start_Time*, Task_Description, Task_Name, Task_Status)  PK(Project_ID,Assigned_To_User_ID,Start_Time)  Assigned_To_User_ID->User(User_ID); Project_ID->Project(Project_ID)
GEN:
  User(user_id*, user_name, password, email, phone, role, registration_time, last_login_time)  PK(user_id)
  Project(project_id*, project_name, project_introduction, responsible_person_id, creation_time, project_status)  PK(project_id)  responsible_person_id->User(user_id)
  Project_Version(version_id*, project_id, version_name, release_date, version_description, is_stable_version)  PK(version_id)  project_id->Project(project_id)
  Task(project_id*, assigned_to_user_id*, task_name*, task_status, start_time, end_time, task_description)  PK(project_id,assigned_to_user_id,task_name)  project_id->Project(project_id); assigned_to_user_id->User(user_id)
  Code_Submission(user_id*, project_id*, submission_time*, submission_description, code_path)  PK(user_id,project_id,submission_time)  user_id->User(user_id); project_id->Project(project_id)
MATCHED UNDER OTHER NAME: Project.project_introduction~Project.Introduction, Project.project_name~Project.Name
ERRORS:
  67552f0a13602ec03b41aa07#0 R gold rule not enforced: PK Task(project_id,assigned_to_user_id,start_time)
  67552f0a13602ec03b41aa07#1 R rule gold forbids: PK Project_Version(version_id)
  67552f0a13602ec03b41aa07#2 R rule gold forbids: PK Task(project_id,assigned_to_user_id,task_name)
  67552f0a13602ec03b41aa07#3 R rule gold forbids: FK Project(responsible_person_id) -> User(user_id)
  67552f0a13602ec03b41aa07#4 R rule gold forbids: FK Project_Version(project_id) -> Project(project_id)

## 38. 67552f0a13602ec03b41a8e7

In the management process of multiplayer competition events (such as card games, board games, or other competitive games), the system needs to record and track players' participation information, match progress, game results, and ranking data. The core purpose of such a system is to provide a platform to organize and manage competitions, ensuring fairness and impartiality, and to offer comprehensive data analysis and reporting functionalities, assisting players and event organizers in understanding match progress and results.

Main functional requirements:  
User (player) management:  
Record basic information for each participating player, including username, contact information, and account status.  

Match management:  
Record basic information for all matches, including match type, start time, end time, and participating players.  

Match result recording:  
Record match results, possibly including each player's score, win-loss status, and ranking.  

Battle record management:  
Record details of each specific battle within a match, involving both sides of the battle, start time, end time, and win-loss status.

GOLD:
  Player(Contact_Information, Gender, Nickname, Player_ID*, Registration_Time)  PK(Player_ID)  Player_ID->Player(Player_ID)
  Match_Information(End_Time, Match_ID*, Name, Start_Time, Total_Participants, Type)  PK(Match_ID)  Match_ID->Match_Information(Match_ID)
  Match_Result(Match_ID*, Player_ID*, Ranking, Total_Score)  PK(Player_ID,Match_ID)
  Battle(Battle_Duration, Match_End_Time, Match_ID*, Match_Start_Time*, Player_1_ID*, Player_2_ID*, Result)  PK(Match_ID,Player_1_ID,Player_2_ID,Match_Start_Time)  Match_ID->Match_Information(Match_ID); Player_1_ID->Player(Player_ID); Player_2_ID->Player(Player_ID)
GEN:
  Player(player_id*, username, contact_info, account_status)  PK(player_id)
  Match(match_id*, match_type, start_time, end_time)  PK(match_id)
  MatchResult(match_id*, player_id*, score, win_loss_status, ranking)  PK(match_id,player_id)  match_id->Match(match_id); player_id->Player(player_id)
  BattleRecord(match_id*, battle_id*, player_id*, opponent_id, start_time, end_time, win_loss_status)  PK(match_id,battle_id,player_id)  match_id->Match(match_id); player_id->Player(player_id); opponent_id->Player(player_id)
MATCHED UNDER OTHER NAME: BattleRecord.battle_id~Battle.Battle_Duration, BattleRecord.end_time~Battle.Match_End_Time, BattleRecord.match_id~Battle.Match_ID, BattleRecord.player_id~Battle.Player_1_ID, BattleRecord.start_time~Battle.Match_Start_Time, Match.end_time~Match_Information.End_Time, Match.match_id~Match_Information.Match_ID, Match.match_type~Match_Information.Type, Match.start_time~Match_Information.Start_Time, MatchResult.match_id~Match_Result.Match_ID, MatchResult.player_id~Match_Result.Player_ID, MatchResult.ranking~Match_Result.Ranking, MatchResult.score~Match_Result.Total_Score, Player.contact_info~Player.Contact_Information, Player.username~Player.Nickname
ERRORS:
  67552f0a13602ec03b41a8e7#0 C Player.Gender
  67552f0a13602ec03b41a8e7#1 C Player.Registration_Time
  67552f0a13602ec03b41a8e7#2 C Match_Information.Name
  67552f0a13602ec03b41a8e7#3 C Match_Information.Total_Participants
  67552f0a13602ec03b41a8e7#4 C Battle.Player_2_ID
  67552f0a13602ec03b41a8e7#5 C Battle.Result
  67552f0a13602ec03b41a8e7#6 R rule gold forbids: PK BattleRecord(match_id,battle_id,player_id)
  67552f0a13602ec03b41a8e7#7 R rule gold forbids: FK MatchResult(match_id) -> Match(match_id)
  67552f0a13602ec03b41a8e7#8 R rule gold forbids: FK MatchResult(player_id) -> Player(player_id)

## 39. 67552f0b13602ec03b41aab5

The system is a product distribution center information management system. In terms of product management, the system maintains detailed information for each product, including Product ID, Name, Unit Price, Stock Quantity, Unit of Measurement, Category, Description, and Storage Location. In terms of distribution personnel management, the system records basic information for each distribution personnel, including Delivery Personnel ID, Name, Phone, Gender, and Position, to facilitate personnel scheduling. In terms of customer management, the system maintains basic information for customers, including Customer ID, Name, Gender, Age, Phone, and Address, ensuring accurate processing and delivery of orders. In terms of order management, the system records complete information for each order, including Customer ID, Product ID, Order Creation Time, Product Quantity, Total Order Price, Delivery Address, Order Status, Estimated Delivery Time, and Responsible Delivery Personnel ID, enabling comprehensive tracking and management of the order process. Through the collaborative operation of these functional modules, the system achieves precise management of product inventory, automation of order processing, and real-time monitoring of the delivery process.

GOLD:
  Product(Category, Description, Location, Name, Product_ID*, Stock_Quantity, Unit_Price, Unit_of_Measurement)  PK(Product_ID)
  Delivery_Personnel(Delivery_Personnel_ID*, Gender, Name, Phone, Position)  PK(Delivery_Personnel_ID)
  Customer(Address, Age, Customer_ID*, Gender, Name, Phone)  PK(Customer_ID)
  Order(Customer_ID, Delivery_Address, Order_Creation_Time, Order_Number*, Order_Status, Total_Order_Price)  PK(Order_Number)  Customer_ID->Customer(Customer_ID)
  Order_Product(Order_ID*, Product_ID*, Product_Quantity)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_Number); Product_ID->Product(Product_ID)
  Order_Delivery(Delivery_Personnel_ID*, Estimated_Delivery_Time, Order_ID*)  PK(Order_ID,Delivery_Personnel_ID)  Delivery_Personnel_ID->Delivery_Personnel(Delivery_Personnel_ID); Order_ID->Order(Order_Number)
GEN:
  Product(product_id*, name, unit_price, stock_quantity, unit_of_measurement, category, description, storage_location)  PK(product_id)
  DeliveryPersonnel(personnel_id*, name, phone, gender, position)  PK(personnel_id)
  Customer(customer_id*, name, gender, age, phone, address)  PK(customer_id)
  Order(customer_id*, product_id*, order_creation_time*, product_quantity, total_order_price, delivery_address, order_status, estimated_delivery_time, responsible_personnel_id)  PK(customer_id,product_id,order_creation_time)  customer_id->Customer(customer_id); product_id->Product(product_id); responsible_personnel_id->DeliveryPersonnel(personnel_id)
MATCHED UNDER OTHER NAME: DeliveryPersonnel.gender~Delivery_Personnel.Gender, DeliveryPersonnel.name~Delivery_Personnel.Name, DeliveryPersonnel.personnel_id~Delivery_Personnel.Delivery_Personnel_ID, DeliveryPersonnel.phone~Delivery_Personnel.Phone, DeliveryPersonnel.position~Delivery_Personnel.Position, Order.product_id~Order.Order_Number, Product.storage_location~Product.Location
ERRORS:
  67552f0b13602ec03b41aab5#0 T Order_Product(Order_ID, Product_ID, Product_Quantity)
  67552f0b13602ec03b41aab5#1 T Order_Delivery(Delivery_Personnel_ID, Estimated_Delivery_Time, Order_ID)
  67552f0b13602ec03b41aab5#2 R gold rule not enforced: PK Order(product_id)
  67552f0b13602ec03b41aab5#3 R rule gold forbids: PK Order(customer_id,product_id,order_creation_time)
  67552f0b13602ec03b41aab5#4 R rule gold forbids: FK Order(product_id) -> Product(product_id)

## 40. 67552f0a13602ec03b41a8ae

This database could be a supply chain management system with the following primary functions:
Region and Country Management: Manage the geographic location information of suppliers and customers, including detailed descriptions of regions and countries. Regions include region names and descriptions, while countries include country names and descriptions.
Product Information Management: Maintain detailed product information such as product name, manufacturer, brand, type, size, and retail price.
Supplier Management: Manage supplier information, including supplier name, address, associated country, contact phone number, and account balance.
Product-Supplier Relationship Management: Manage the supply relationships between products and suppliers, including the quantity of products supplied by suppliers and supply costs.
Customer Management: Manage customer information, including customer name, address, associated country, contact phone number, account balance, and market segment.
Order Management: Manage customer orders, including order status, total price, order date, priority, and handler. The system also details the products included in each order, including quantity, extended price, discount, tax, return indicator, status, shipment date, committed date, receipt date, shipping instructions, and shipping method.
Each supplier and customer is associated with a region.

GOLD:
  Country(Country_Description, Country_ID*, Country_Name)  PK(Country_ID)
  Product(Brand, Manufacturer, Name, Product_ID*, Retail_Price, Size, Type)  PK(Product_ID)
  Region(Country_ID, Region_Description, Region_ID*, Region_Name)  PK(Region_ID)  Country_ID->Country(Country_ID)
  Supplier(Account_Balance, Address, Phone_Number, Region_ID, Supplier_ID*, Supplier_Name)  PK(Supplier_ID)  Region_ID->Region(Region_ID)
  Customer(Account_Balance, Address, Customer_ID*, Market_Segment, Name, Phone_Number, Region_ID)  PK(Customer_ID)  Region_ID->Region(Region_ID)
  Supplier_Supplies_Product(Product_ID*, Supplier_ID*, Supply_Cost, Supply_Quantity)  PK(Product_ID,Supplier_ID)  Product_ID->Product(Product_ID); Supplier_ID->Supplier(Supplier_ID)
  Order(Customer_ID, Handler, Order_Date, Order_ID*, Order_Status, Priority, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Order_Composed_of_Products(Discount, Extended_Price, Order_ID*, Product_ID*, Quantity, Receipt_Date, Return_Indicator, Shipment_Date*, Shipping_Instructions, Shipping_Method, Status, Tax)  PK(Order_ID,Product_ID,Shipment_Date)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
GEN:
  Region(region_id*, region_name, description)  PK(region_id)
  Country(country_id*, country_name, description, region_id)  PK(country_id)  region_id->Region(region_id)
  Product(product_id*, product_name, manufacturer, brand, type, size, retail_price)  PK(product_id)
  Supplier(supplier_id*, supplier_name, address, country_id, contact_phone, account_balance, region_id)  PK(supplier_id)  country_id->Country(country_id); region_id->Region(region_id)
  Product_Supplier(product_id*, supplier_id*, quantity, supply_cost)  PK(product_id,supplier_id)  product_id->Product(product_id); supplier_id->Supplier(supplier_id)
  Customer(customer_id*, customer_name, address, country_id, contact_phone, account_balance, market_segment, region_id)  PK(customer_id)  country_id->Country(country_id); region_id->Region(region_id)
  Order(order_id*, customer_id, order_status, total_price, order_date, priority, handler)  PK(order_id)  customer_id->Customer(customer_id)
  Order_Line(order_id*, product_id*, quantity, extended_price, discount, tax, return_indicator, status, shipment_date, committed_date, receipt_date, shipping_instructions, shipping_method)  PK(order_id,product_id)  order_id->Order(order_id); product_id->Product(product_id)
MATCHED UNDER OTHER NAME: Country.description~Country.Country_Description, Customer.contact_phone~Customer.Phone_Number, Customer.customer_name~Customer.Name, Order_Line.discount~Order_Composed_of_Products.Discount, Order_Line.extended_price~Order_Composed_of_Products.Extended_Price, Order_Line.order_id~Order_Composed_of_Products.Order_ID, Order_Line.product_id~Order_Composed_of_Products.Product_ID, Order_Line.quantity~Order_Composed_of_Products.Quantity, Order_Line.receipt_date~Order_Composed_of_Products.Receipt_Date, Order_Line.return_indicator~Order_Composed_of_Products.Return_Indicator, Order_Line.shipment_date~Order_Composed_of_Products.Shipment_Date, Order_Line.shipping_instructions~Order_Composed_of_Products.Shipping_Instructions, Order_Line.shipping_method~Order_Composed_of_Products.Shipping_Method, Order_Line.status~Order_Composed_of_Products.Status, Order_Line.tax~Order_Composed_of_Products.Tax, Product.product_name~Product.Name, Product_Supplier.product_id~Supplier_Supplies_Product.Product_ID, Product_Supplier.quantity~Supplier_Supplies_Product.Supply_Quantity, Product_Supplier.supplier_id~Supplier_Supplies_Product.Supplier_ID, Product_Supplier.supply_cost~Supplier_Supplies_Product.Supply_Cost, Region.description~Region.Region_Description, Supplier.contact_phone~Supplier.Phone_Number
ERRORS:
  67552f0a13602ec03b41a8ae#0 C Region.Country_ID
  67552f0a13602ec03b41a8ae#1 R gold rule not enforced: PK Order_Line(order_id,product_id,shipment_date)
  67552f0a13602ec03b41a8ae#2 R rule gold forbids: PK Order_Line(order_id,product_id)

## 41. 67552f0a13602ec03b41a875

This is an e-commerce system used to manage product information, order information, as well as related tax and geographic location data. The system allows adding, editing, and deleting product information, including product title, type, brand, price, image link, and click count. Multiple descriptions can be added to each product, including description content and type.

The system also handles address management, including postal codes, states, and city information, enabling users to select addresses conveniently when placing orders. Tax rates are recorded based on different postal codes and regions to ensure accurate tax calculations.

The system records users’ order information, including order price, tax, total price, order date, customers’ personal information, address information, payment method, and shipping method. It keeps track of products and quantities in each order, supporting detailed query and management of orders.

By analyzing product click counts, the system helps identify user interests and behavior, providing data support for marketing strategies.

GOLD:
  Product(Brand, Click_Count, Image_Link, Price, Product_ID*, Product_Title, Product_Type)  PK(Product_ID)
  Address(City, Postal_Code*, State)  PK(Postal_Code)
  Customer(Customer_ID*, Email, Name, Phone_Number)  PK(Customer_ID)
  Product_Description(Description_Content, Description_ID*, Description_Type, Product_ID)  PK(Description_ID)  Product_ID->Product(Product_ID)
  Tax_Rate(Postal_Code, Tax_Rate, Tax_Rate_ID*)  PK(Tax_Rate_ID)  Postal_Code->Address(Postal_Code)
  Order(Customer_ID, Order_Date, Order_ID*, Order_Price, Payment_Method, Postal_Code, Shipping_Method, Tax, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID); Postal_Code->Address(Postal_Code)
  Order_Detail(Detail_ID*, Order_ID, Product_ID, Quantity)  PK(Detail_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
GEN:
  Product(product_id*, title, type, brand, price, image_link, click_count)  PK(product_id)
  Product_Description(product_id*, description_type*, content)  PK(product_id,description_type)  product_id->Product(product_id)
  Address(postal_code*, state*, city*)  PK(postal_code,state,city); UQ(postal_code)
  Tax_Rate(postal_code*, region*, rate)  PK(postal_code,region)  postal_code->Address(postal_code)
  Order(order_id*, customer_name, customer_address_postal_code, customer_address_state, customer_address_city, payment_method, shipping_method, order_date, order_price, tax, total_price)  PK(order_id)  customer_address_postal_code->Address(postal_code)
  Order_Item(order_id*, product_id*, quantity)  PK(order_id,product_id)  order_id->Order(order_id); product_id->Product(product_id)
MATCHED UNDER OTHER NAME: Order.customer_address_city~Order.Customer_ID, Order.customer_address_postal_code~Order.Postal_Code, Order_Item.order_id~Order_Detail.Order_ID, Order_Item.product_id~Order_Detail.Product_ID, Order_Item.quantity~Order_Detail.Quantity, Product.title~Product.Product_Title, Product.type~Product.Product_Type, Product_Description.content~Product_Description.Description_Content, Tax_Rate.rate~Tax_Rate.Tax_Rate
ERRORS:
  67552f0a13602ec03b41a875#0 T Customer(Customer_ID, Email, Name, Phone_Number)
  67552f0a13602ec03b41a875#1 C Product_Description.Description_ID
  67552f0a13602ec03b41a875#2 C Tax_Rate.Tax_Rate_ID
  67552f0a13602ec03b41a875#3 C Order_Detail.Detail_ID
  67552f0a13602ec03b41a875#4 R rule gold forbids: PK Product_Description(product_id,description_type)
  67552f0a13602ec03b41a875#5 R rule gold forbids: PK Address(postal_code,state,city)
  67552f0a13602ec03b41a875#6 R rule gold forbids: PK Order_Item(order_id,product_id)

## 42. 67552f0a13602ec03b41a810

The system manages the copyright information of movies, primarily including key data such as movies, copyright holders, and licenses. The Movie table records the basic information of a movie, comprising "Movie ID,""Name,""Type," and "Release Date." The Copyright Holder table is used to record detailed information of copyright holders, including "Holder ID,""Name,""Email," and "Phone." The License table uses "License ID" as the Primary key, linked to "Movie ID" (Foreign key, referencing the Movie table) and "Holder ID" (Foreign key, referencing the Copyright Holder table), documenting the type of license, start time, and end time, clarifying the licensing relationship between copyright holders and movies. The entire system effectively manages the movie's copyright holdings, licensing periods, and related holder information, ensuring the compliance and transparency of copyrights.


GOLD:
  Movie(Movie_ID*, Movie_Name, Movie_Type, Release_Date)  PK(Movie_ID)
  Copyright_Holder(Email, Holder_ID*, Holder_Name, Phone)  PK(Holder_ID)
  License_Movie(End_Time, Holder_ID*, License_Type, Movie_ID*, Start_Time)  PK(Movie_ID,Holder_ID)  Holder_ID->Copyright_Holder(Holder_ID); Movie_ID->Movie(Movie_ID)
GEN:
  Movie(Movie_ID*, Name, Type, Release_Date)  PK(Movie_ID)
  Copyright_Holder(Holder_ID*, Name, Email, Phone)  PK(Holder_ID)
  License(License_ID*, Movie_ID, Holder_ID, License_Type, Start_Time, End_Time)  PK(License_ID)  Movie_ID->Movie(Movie_ID); Holder_ID->Copyright_Holder(Holder_ID)
MATCHED UNDER OTHER NAME: Copyright_Holder.Name~Copyright_Holder.Holder_Name, License.End_Time~License_Movie.End_Time, License.Holder_ID~License_Movie.Holder_ID, License.License_Type~License_Movie.License_Type, License.Movie_ID~License_Movie.Movie_ID, License.Start_Time~License_Movie.Start_Time, Movie.Name~Movie.Movie_Name, Movie.Type~Movie.Movie_Type
ERRORS:
  67552f0a13602ec03b41a810#0 R gold rule not enforced: PK License(Movie_ID,Holder_ID)

## 43. 67552f0a13602ec03b41a7d8

  A civil engineering company owns multiple pieces of equipment. Each piece of equipment has an equipment ID, equipment name, model, purchase date, purchase price, and status. The company has multiple projects. Each project has a project ID, project name, project description, and creation time. Each project can use multiple pieces of equipment. Equipment usage records need to include project ID, equipment ID, usage date, usage time, and user. The equipment management information system needs to be able to record equipment and equipment usage.


GOLD:
  equipment(equipment_ID*, equipment_name, model, purchase_date, purchase_price, status)  PK(equipment_ID)
  project(creation_time, project_ID*, project_description, project_name)  PK(project_ID)
  equipment_usage_record(equipment_ID*, project_ID*, usage_date*, usage_record_ID, usage_time, user)  PK(project_ID,equipment_ID,usage_date)  equipment_ID->equipment(equipment_ID); project_ID->project(project_ID)
GEN:
  equipment(equipment_id*, equipment_name, model, purchase_date, purchase_price, status)  PK(equipment_id)
  project(project_id*, project_name, project_description, creation_time)  PK(project_id)
  usage_record(project_id*, equipment_id*, usage_date*, usage_time*, user)  PK(project_id,equipment_id,usage_date,usage_time)  project_id->project(project_id); equipment_id->equipment(equipment_id)
MATCHED UNDER OTHER NAME: usage_record.equipment_id~equipment_usage_record.equipment_ID, usage_record.project_id~equipment_usage_record.project_ID, usage_record.usage_date~equipment_usage_record.usage_date, usage_record.usage_time~equipment_usage_record.usage_time, usage_record.user~equipment_usage_record.user
ERRORS:
  67552f0a13602ec03b41a7d8#0 C equipment_usage_record.usage_record_ID
  67552f0a13602ec03b41a7d8#1 R gold rule not enforced: PK usage_record(project_id,equipment_id,usage_date)
  67552f0a13602ec03b41a7d8#2 R rule gold forbids: PK usage_record(project_id,equipment_id,usage_date,usage_time)

## 44. 67552f0b13602ec03b41aa24

The online examination system shall include functions such as user management, question bank management, and exam management.
The system shall have different user roles, such as student, teacher, and administrator. Each user shall have a unique ID, real name, contact information, and other details.
The question bank shall contain various questions. Each question shall have a difficulty level, content, options, correct answer, explanation, and belong to a category.
Administrators shall be able to create exams, set the exam name, description, time range, status, and select questions from the question bank to include in the exam, specifying the order of the questions.
Students shall be able to take exams. After submitting answers, the system shall record the exam score and the answer status for each question, including the user's answer and whether it is correct.
The exam score shall include the student's score and submission time.

GOLD:
  Role(Role_ID*, Role_Name)  PK(Role_ID)
  Category(Category_ID*, Category_Name)  PK(Category_ID)
  User(Contact_Information, Name, Role_ID, User_ID*)  PK(User_ID)  Role_ID->Role(Role_ID)
  Question(Category_ID, Content, Correct_Answer, Difficulty_Level, Explanation, Options, Question_ID*)  PK(Question_ID)  Category_ID->Category(Category_ID)
  Exam(Creator_ID, Description, Exam_ID*, Exam_Name, Status, Time_Range)  PK(Exam_ID)  Creator_ID->User(User_ID)
  Exam_Question(Exam_ID*, Question_ID*, Sequence)  PK(Exam_ID,Question_ID)  Exam_ID->Exam(Exam_ID); Question_ID->Question(Question_ID)
  User_Answer_Sheet(Exam_ID*, Score, Student_ID*, Submission_Time)  PK(Student_ID,Exam_ID)  Exam_ID->Exam(Exam_ID); Student_ID->User(User_ID)
GEN:
  users(user_id*, real_name, contact_info, role)  PK(user_id)
  categories(category_id*, category_name)  PK(category_id)
  questions(question_id*, content, options, correct_answer, explanation, difficulty_level, category_id)  PK(question_id)  category_id->categories(category_id)
  exams(exam_id*, exam_name, description, start_time, end_time, status)  PK(exam_id)
  exam_questions(exam_id*, question_id*, question_order)  PK(exam_id,question_id)  exam_id->exams(exam_id); question_id->questions(question_id)
  exam_submissions(exam_id*, user_id*, score, submission_time)  PK(exam_id,user_id)  exam_id->exams(exam_id); user_id->users(user_id)
  question_answers(exam_id*, user_id*, question_id*, user_answer, is_correct)  PK(exam_id,user_id,question_id)  exam_id->exams(exam_id); user_id->users(user_id); question_id->questions(question_id)
MATCHED UNDER OTHER NAME: categories.category_id~Category.Category_ID, categories.category_name~Category.Category_Name, exam_questions.exam_id~Exam_Question.Exam_ID, exam_questions.question_id~Exam_Question.Question_ID, exam_submissions.exam_id~User_Answer_Sheet.Exam_ID, exam_submissions.score~User_Answer_Sheet.Score, exam_submissions.submission_time~User_Answer_Sheet.Submission_Time, exam_submissions.user_id~User_Answer_Sheet.Student_ID, exams.description~Exam.Description, exams.exam_id~Exam.Exam_ID, exams.exam_name~Exam.Exam_Name, exams.start_time~Exam.Time_Range, exams.status~Exam.Status, questions.category_id~Question.Category_ID, questions.content~Question.Content, questions.correct_answer~Question.Correct_Answer, questions.difficulty_level~Question.Difficulty_Level, questions.explanation~Question.Explanation, questions.options~Question.Options, questions.question_id~Question.Question_ID, users.contact_info~User.Contact_Information, users.real_name~User.Name, users.role~User.Role_ID, users.user_id~User.User_ID
ERRORS:
  67552f0b13602ec03b41aa24#0 T Role(Role_ID, Role_Name)
  67552f0b13602ec03b41aa24#1 C Exam.Creator_ID
  67552f0b13602ec03b41aa24#2 C Exam_Question.Sequence

## 45. 67552f0a13602ec03b41a987

In an e-commerce system,
users can browse products and add them to the shopping cart, select the product quantity and apply discounts. When generating an order, the shipping address and payment method need to be specified.
The system includes product information management. Each product has a unique Product ID, Product Name, Original Price, and Discounted Price.       
Order information includes Order Number, User ID, Shipping Address, Amount Paid, Order Time, Payment Time, and Order Status.
The shopping cart records User ID, Product ID, Product Quantity, Discount Amount, and Total Amount.
Please design the database for this e-commerce system based on the above description.

GOLD:
  User(Email, Password, Registration_Time, User_ID*, Username)  PK(User_ID)
  Product(Discounted_Price, Original_Price, Product_ID*, Product_Name)  PK(Product_ID)
  Order(Amount_Paid, Order_Number*, Order_Status, Order_Time, Payment_Time, Shipping_Address, User_ID)  PK(Order_Number)  User_ID->User(User_ID)
  Shopping_Cart(Discount_Amount, Product_ID*, Product_Quantity, Total_Amount, User_ID*)  PK(User_ID,Product_ID)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
GEN:
  Product(product_id*, product_name, original_price, discounted_price)  PK(product_id)
  Order(order_number*, user_id, shipping_address, amount_paid, order_time, payment_time, order_status)  PK(order_number)  user_id->Product(product_id)
  Shopping_Cart(user_id*, product_id*, product_quantity, discount_amount, total_amount)  PK(user_id,product_id)  user_id->Product(product_id); product_id->Product(product_id)
MATCHED UNDER OTHER NAME: none
ERRORS:
  67552f0a13602ec03b41a987#0 T User(Email, Password, Registration_Time, User_ID, Username)
  67552f0a13602ec03b41a987#1 R rule gold forbids: FK Order(user_id) -> Product(product_id)
  67552f0a13602ec03b41a987#2 R rule gold forbids: FK Shopping_Cart(user_id) -> Product(product_id)

## 46. 67552f0a13602ec03b41a8e9

A social networking platform manages its users' account information and the interactions among users. Users must provide a username when registering and may optionally provide an email address and phone number. Users can enter their date of birth and upload a personal avatar; the system stores the file path for the avatar. Each user account's creation time and the time of the last information modification are recorded.

Users can post updates on the platform, which may include text, images, or videos. Each update has a posting time and content type. Users can follow each other, with the follow relationship including the follower and the followed, and the follow time is recorded.

Additionally, users can comment on other users' updates. Comment details include the comment content, comment time, and commenter information. 

GOLD:
  User(Avatar_Path, Creation_Time, Date_of_Birth, Email_Address, Last_Modification_Time, Phone_Number, User_ID*, Username)  PK(User_ID)
  Update(Content, Content_Type, Posting_Time, Update_ID*, User_ID)  PK(Update_ID)  User_ID->User(User_ID)
  Follow_Relationship(Follow_Time, Followed_ID*, Follower_ID*)  PK(Follower_ID,Followed_ID)  Followed_ID->User(User_ID); Follower_ID->User(User_ID)
  Comment(Comment_Content, Comment_ID*, Comment_Time, Commenter_ID, Update_ID)  PK(Comment_ID)  Commenter_ID->User(User_ID); Update_ID->Update(Update_ID)
GEN:
  users(username*, email, phone_number, date_of_birth, avatar_path, creation_time, last_modification_time)  PK(username)
  updates(update_id*, user_id, content, content_type, posting_time)  PK(update_id)  user_id->users(username)
  follows(follower_id*, followed_id*, follow_time)  PK(follower_id,followed_id)  follower_id->users(username); followed_id->users(username)
  comments(comment_id*, update_id, commenter_id, content, comment_time)  PK(comment_id)  update_id->updates(update_id); commenter_id->users(username)
MATCHED UNDER OTHER NAME: comments.comment_id~Comment.Comment_ID, comments.comment_time~Comment.Comment_Time, comments.commenter_id~Comment.Commenter_ID, comments.content~Comment.Comment_Content, comments.update_id~Comment.Update_ID, follows.follow_time~Follow_Relationship.Follow_Time, follows.followed_id~Follow_Relationship.Followed_ID, follows.follower_id~Follow_Relationship.Follower_ID, updates.content~Update.Content, updates.content_type~Update.Content_Type, updates.posting_time~Update.Posting_Time, updates.update_id~Update.Update_ID, updates.user_id~Update.User_ID, users.avatar_path~User.Avatar_Path, users.creation_time~User.Creation_Time, users.date_of_birth~User.Date_of_Birth, users.email~User.Email_Address, users.last_modification_time~User.Last_Modification_Time, users.phone_number~User.Phone_Number, users.username~User.Username
ERRORS:
  67552f0a13602ec03b41a8e9#0 C User.User_ID
  67552f0a13602ec03b41a8e9#1 R rule gold forbids: PK users(username)
  67552f0a13602ec03b41a8e9#2 R rule gold forbids: FK updates(user_id) -> users(username)
  67552f0a13602ec03b41a8e9#3 R rule gold forbids: FK follows(follower_id) -> users(username)
  67552f0a13602ec03b41a8e9#4 R rule gold forbids: FK follows(followed_id) -> users(username)
  67552f0a13602ec03b41a8e9#5 R rule gold forbids: FK comments(commenter_id) -> users(username)

## 47. 67552f0a13602ec03b41a8dc

Business Requirements Description:
This database is for a virtual investment or gaming system where users can engage in virtual stock trading or similar investment activities, and their operations and earnings are recorded. The main features of the system are:
1.User Management: User registration and login functionality, recording usernames and virtual currency balances.
2.Log Recording: Tracks user activities or statistics on a daily basis. Each log entry includes user ID, date, and record value. This allows tracking user activities and changes.
3.Portfolio Management: Users can hold multiple stocks or investment assets. Each stock has a unique stock code, stock price, issue date, and company name. The system records the stock code, quantity, and earnings for each stock held by each user.
4.Hall of Fame: Initially, the system tracked user investment earnings to display the best-performing users. Now the earnings value is included directly in the portfolio management.
This system can be used for virtual stock trading platforms, investment simulation games, or other similar applications, helping users learn and practice investment strategies.


GOLD:
  User(user_ID*, username, virtual_currency_balance)  PK(user_ID)
  Stock(company_name, issue_date, stock_code*, stock_price)  PK(stock_code)
  Log(date, log_ID*, record_value, user_ID)  PK(log_ID)  user_ID->User(user_ID)
  User_Investment_Stock(earnings_value, quantity_held, stock_code*, user_ID*)  PK(user_ID,stock_code)  stock_code->Stock(stock_code); user_ID->User(user_ID)
GEN:
  User(user_id*, username, virtual_currency_balance)  PK(user_id)
  User_Log(user_id*, log_date*, record_value)  PK(user_id,log_date)  user_id->User(user_id)
  Stock(stock_code*, stock_price, issue_date, company_name)  PK(stock_code)
  Portfolio(user_id*, stock_code*, quantity, earnings)  PK(user_id,stock_code)  user_id->User(user_id); stock_code->Stock(stock_code)
MATCHED UNDER OTHER NAME: Portfolio.earnings~User_Investment_Stock.earnings_value, Portfolio.quantity~User_Investment_Stock.quantity_held, Portfolio.stock_code~User_Investment_Stock.stock_code, Portfolio.user_id~User_Investment_Stock.user_ID, User_Log.log_date~Log.date, User_Log.record_value~Log.record_value, User_Log.user_id~Log.user_ID
ERRORS:
  67552f0a13602ec03b41a8dc#0 C Log.log_ID
  67552f0a13602ec03b41a8dc#1 R rule gold forbids: PK User_Log(user_id,log_date)

## 48. 67552f0b13602ec03b41aaa4

"The system is required to routinely record patients' vital signs, including temperature, blood pressure, heart rate, and other data, generating a unique log ID and record time for each entry. These vital signs will be formatted and stored in a log file. If any vital sign exceeds the preset normal range, the system will send an alert message, including alert ID, patient ID, abnormal vital signs, alert time, and alert content. The preset normal ranges are maintained by doctors, and the system will save these normal range details for comparison."

GOLD:
  Patient(Age, Contact_Number, Emergency_Contact_Number, Name, Patient_ID*)  PK(Patient_ID)
  Medical_Record(Blood_Pressure, Heart_Rate, Patient_ID, Record_ID*, Record_Time, Temperature)  PK(Record_ID)  Patient_ID->Patient(Patient_ID)
  Alert_Record(Abnormal_Record_ID, Alert_Content, Alert_ID*, Alert_Time)  PK(Alert_ID)  Abnormal_Record_ID->Medical_Record(Record_ID)
GEN:
  vital_sign_log(log_id*, record_time, patient_id, temperature, blood_pressure, heart_rate, other_data)  PK(log_id)
  alert(alert_id*, patient_id, abnormal_vital_signs, alert_time, alert_content)  PK(alert_id)
  normal_range(doctor_id*, vital_type*, min_value, max_value)  PK(doctor_id,vital_type)
MATCHED UNDER OTHER NAME: alert.abnormal_vital_signs~Alert_Record.Abnormal_Record_ID, alert.alert_content~Alert_Record.Alert_Content, alert.alert_id~Alert_Record.Alert_ID, alert.alert_time~Alert_Record.Alert_Time, vital_sign_log.blood_pressure~Medical_Record.Blood_Pressure, vital_sign_log.heart_rate~Medical_Record.Heart_Rate, vital_sign_log.log_id~Medical_Record.Record_ID, vital_sign_log.patient_id~Medical_Record.Patient_ID, vital_sign_log.record_time~Medical_Record.Record_Time, vital_sign_log.temperature~Medical_Record.Temperature
ERRORS:
  67552f0b13602ec03b41aaa4#0 T Patient(Age, Contact_Number, Emergency_Contact_Number, Name, Patient_ID)
  67552f0b13602ec03b41aaa4#1 R gold rule not enforced: FK alert(abnormal_vital_signs) -> vital_sign_log(log_id)

## 49. 67552f0a13602ec03b41a850

The document management system of a university needs to manage multiple types of documents. Each document type has a unique identifier and name, as well as a version number.
Each document type can have multiple status categories, such as "Lifecycle Status", "Approval Status", etc. Each status category has a corresponding version number and multiple statuses. Each status has a sequence number indicating its position in the process.

GOLD:
  Document_Type(Document_Type_ID*, Name, Version_Number)  PK(Document_Type_ID)
  Status_Category(Name, Status_Category_ID*, Version_Number)  PK(Status_Category_ID)
  Status(Name, Sequence_Number, Status_ID*)  PK(Status_ID)
  Status_Category_Document_Type(Document_Type_ID*, Status_Category_ID*)  PK(Status_Category_ID,Document_Type_ID)  Document_Type_ID->Document_Type(Document_Type_ID); Status_Category_ID->Status_Category(Status_Category_ID)
  Status_Status_Category(Status_Category_ID*, Status_ID*)  PK(Status_ID,Status_Category_ID)  Status_Category_ID->Status_Category(Status_Category_ID); Status_ID->Status(Status_ID)
GEN:
  document_type(type_id*, name, version_number)  PK(type_id)
  status_category(type_id*, category_name*, version_number)  PK(type_id,category_name)  type_id->document_type(type_id)
  status(type_id*, category_name*, status_name*, sequence_number)  PK(type_id,category_name,status_name)  type_id,category_name->status_category(type_id,category_name)
MATCHED UNDER OTHER NAME: document_type.type_id~Document_Type.Document_Type_ID, status.status_name~Status.Name, status_category.category_name~Status_Category.Name
ERRORS:
  67552f0a13602ec03b41a850#0 T Status_Category_Document_Type(Document_Type_ID, Status_Category_ID)
  67552f0a13602ec03b41a850#1 T Status_Status_Category(Status_Category_ID, Status_ID)
  67552f0a13602ec03b41a850#2 C Status_Category.Status_Category_ID
  67552f0a13602ec03b41a850#3 C Status.Status_ID

## 50. 67552f0a13602ec03b41aa06

The main functions of the e-commerce platform system include user management, product management, shopping cart function, order management, etc., which supports users to browse products, add to shopping cart, place orders to purchase products, pay orders, etc. The system includes the following functions:
1. User management: used to record the registered users of the platform, including user ID, user name, password, phone number, email, registration time, last login time, and delivery address. It is mainly used to store the basic information of users, and record the registration and login status of users, and store the delivery address of users.
2. Product management: record the information of products sold on the platform, including the product name, product description, product sales price, inventory quantity, and sales quantity of the products.
3. Product addition to shopping cart: record the information of users adding products to the shopping cart. Including the time of adding to the shopping cart and the number of products, it is used to track which products each user adds to the shopping cart.
4. Purchase of products: record the order information of users purchasing products, including the number of products purchased, the total price and the payment method. It is used to record the product information of users who have successfully placed orders.

GOLD:
  User(Delivery_address, Email, Last_login_time, Password, Phone, Registration_time, User_ID*, User_name)  PK(User_ID)
  Product(Inventory_quantity, Name, Product_ID*, Product_description, Product_sales_price, Sales_quantity)  PK(Product_ID)
  Product_added_to_cart(Add_to_cart_time*, Product_ID*, Product_quantity, User_ID*)  PK(User_ID,Product_ID,Add_to_cart_time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  Purchase_product(Payment_method, Product_ID*, Purchase_quantity, Purchase_time*, Total_order_price, User_ID*)  PK(User_ID,Product_ID,Purchase_time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
GEN:
  users(user_id*, user_name, password, phone_number, email, registration_time, last_login_time, delivery_address)  PK(user_id)
  products(product_id*, product_name, product_description, sales_price, inventory_quantity, sales_quantity)  PK(product_id)
  cart_items(user_id*, product_id*, add_time*, quantity)  PK(user_id,product_id,add_time)  user_id->users(user_id); product_id->products(product_id)
  orders(order_id*, user_id, product_id, quantity, total_price, payment_method)  PK(order_id)  user_id->users(user_id); product_id->products(product_id)
MATCHED UNDER OTHER NAME: cart_items.add_time~Product_added_to_cart.Add_to_cart_time, cart_items.product_id~Product_added_to_cart.Product_ID, cart_items.quantity~Product_added_to_cart.Product_quantity, cart_items.user_id~Product_added_to_cart.User_ID, orders.payment_method~Purchase_product.Payment_method, orders.product_id~Purchase_product.Product_ID, orders.quantity~Purchase_product.Purchase_quantity, orders.total_price~Purchase_product.Total_order_price, orders.user_id~Purchase_product.User_ID, products.inventory_quantity~Product.Inventory_quantity, products.product_description~Product.Product_description, products.product_id~Product.Product_ID, products.product_name~Product.Name, products.sales_price~Product.Product_sales_price, products.sales_quantity~Product.Sales_quantity, users.delivery_address~User.Delivery_address, users.email~User.Email, users.last_login_time~User.Last_login_time, users.password~User.Password, users.phone_number~User.Phone, users.registration_time~User.Registration_time, users.user_id~User.User_ID, users.user_name~User.User_name
ERRORS:
  67552f0a13602ec03b41aa06#0 C Purchase_product.Purchase_time

## 51. 67552f0b13602ec03b41aadb

The database for an online pharmacy system shall be designed and implemented with the following requirements:

The system shall support customer registration, including filling out customer information, payment methods, and signing an authorization agreement; and login, allowing only registered customers to log in.

The system shall support prescription entry and submission, including filling out doctor information and medication information; and prescription validation, verifying doctor information and sending confirmation requests. The prescription status shall be set to "Invalid Doctor Information", "Invalid Prescription", "Unable to Review", or "Approved for Payment" based on the doctor's response or timeout.

The system shall support medication purchase, automatically calculating medication prices and mailing to customers who have paid.


GOLD:
  Customer(Address, Agreement_Status, Contact_Information, Customer_ID*, Email, Name, Password)  PK(Customer_ID)
  Medication(Dosage, Medication_ID*, Medication_Name, Price, Stock_Quantity)  PK(Medication_ID)
  Payment_Method(Customer_ID*, Payment_Details, Payment_Method_ID*, Payment_Type)  PK(Payment_Method_ID,Customer_ID)  Customer_ID->Customer(Customer_ID)
  Prescription(Customer_ID, Doctor_Contact_Information, Doctor_Hospital, Doctor_Name, Prescription_ID*, Prescription_Status, Submission_Time)  PK(Prescription_ID)  Customer_ID->Customer(Customer_ID)
  Prescription_Medication_Association(Medication_ID*, Prescription_ID*, Quantity)  PK(Prescription_ID,Medication_ID)  Medication_ID->Medication(Medication_ID); Prescription_ID->Prescription(Prescription_ID)
  Order(Customer_ID, Mailing_Address, Order_ID*, Order_Status, Order_Time, Prescription_ID, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID); Prescription_ID->Prescription_Medication_Association(Prescription_ID)
  Verification_Log(Log_ID*, Prescription_ID, Verification_Result, Verification_Time)  PK(Log_ID)  Prescription_ID->Prescription_Medication_Association(Prescription_ID)
GEN:
  Customer(customer_id*, name, email, password_hash, is_registered)  PK(customer_id)
  PaymentMethod(payment_id*, customer_id, card_number, expiry_date)  PK(payment_id)  customer_id->Customer(customer_id)
  AuthorizationAgreement(agreement_id*, customer_id, signed_date)  PK(agreement_id)  customer_id->Customer(customer_id)
  Doctor(doctor_id*, name, license_number)  PK(doctor_id)
  Medication(medication_id*, name, price)  PK(medication_id)
  Prescription(prescription_id*, customer_id, doctor_id, medication_id, submission_time, status)  PK(prescription_id)  customer_id->Customer(customer_id); doctor_id->Doctor(doctor_id); medication_id->Medication(medication_id)
  Purchase(purchase_id*, customer_id, prescription_id, payment_id, purchase_time, total_price, is_mailed)  PK(purchase_id)  customer_id->Customer(customer_id); prescription_id->Prescription(prescription_id); payment_id->PaymentMethod(payment_id)
MATCHED UNDER OTHER NAME: AuthorizationAgreement.agreement_id~Prescription_Medication_Association.Prescription_ID, AuthorizationAgreement.customer_id~Prescription_Medication_Association.Medication_ID, Customer.password_hash~Customer.Password, Doctor.doctor_id~Verification_Log.Log_ID, Doctor.license_number~Verification_Log.Prescription_ID, Medication.name~Medication.Medication_Name, PaymentMethod.customer_id~Payment_Method.Customer_ID, PaymentMethod.payment_id~Payment_Method.Payment_Method_ID, Prescription.doctor_id~Prescription.Doctor_Contact_Information, Prescription.status~Prescription.Prescription_Status, Purchase.customer_id~Order.Customer_ID, Purchase.is_mailed~Order.Mailing_Address, Purchase.prescription_id~Order.Prescription_ID, Purchase.purchase_id~Order.Order_ID, Purchase.purchase_time~Order.Order_Time, Purchase.total_price~Order.Total_Price
ERRORS:
  67552f0b13602ec03b41aadb#0 C Customer.Address
  67552f0b13602ec03b41aadb#1 C Customer.Agreement_Status
  67552f0b13602ec03b41aadb#2 C Customer.Contact_Information
  67552f0b13602ec03b41aadb#3 C Medication.Dosage
  67552f0b13602ec03b41aadb#4 C Medication.Stock_Quantity
  67552f0b13602ec03b41aadb#5 C Payment_Method.Payment_Details
  67552f0b13602ec03b41aadb#6 C Payment_Method.Payment_Type
  67552f0b13602ec03b41aadb#7 C Prescription.Doctor_Hospital
  67552f0b13602ec03b41aadb#8 C Prescription.Doctor_Name
  67552f0b13602ec03b41aadb#9 C Prescription_Medication_Association.Quantity
  67552f0b13602ec03b41aadb#10 C Order.Order_Status
  67552f0b13602ec03b41aadb#11 C Verification_Log.Verification_Result
  67552f0b13602ec03b41aadb#12 C Verification_Log.Verification_Time
  67552f0b13602ec03b41aadb#13 R gold rule not enforced: FK AuthorizationAgreement(customer_id) -> Medication(medication_id)
  67552f0b13602ec03b41aadb#14 R gold rule not enforced: FK AuthorizationAgreement(agreement_id) -> Prescription(prescription_id)
  67552f0b13602ec03b41aadb#15 R gold rule not enforced: FK Purchase(prescription_id) -> AuthorizationAgreement(agreement_id)
  67552f0b13602ec03b41aadb#16 R gold rule not enforced: FK Doctor(license_number) -> AuthorizationAgreement(agreement_id)
  67552f0b13602ec03b41aadb#17 R rule gold forbids: PK PaymentMethod(payment_id)
  67552f0b13602ec03b41aadb#18 R rule gold forbids: PK AuthorizationAgreement(agreement_id)
  67552f0b13602ec03b41aadb#19 R rule gold forbids: FK AuthorizationAgreement(customer_id) -> Customer(customer_id)
  67552f0b13602ec03b41aadb#20 R rule gold forbids: FK Prescription(doctor_id) -> Doctor(doctor_id)

## 52. 67552f0a13602ec03b41a7b6

The business requirements for a company's equipment management system are as follows: The company owns various types of equipment, each with a unique Equipment ID, name, model, and usage frequency. To effectively manage the equipment, the system needs to record each equipment's usage, including usage time, user, and location. It should also track the equipment's maintenance history, including maintenance time, maintenance content, and maintenance personnel. The system must manage equipment information, usage records, and maintenance records to enable querying of equipment usage and maintenance history.

GOLD:
  Equipment(Equipment_ID*, Model, Name)  PK(Equipment_ID)
  Usage_Record(Equipment_ID*, Usage_Location, Usage_Time*, User)  PK(Equipment_ID,Usage_Time)  Equipment_ID->Equipment(Equipment_ID)
  Maintenance_Record(Equipment_ID*, Maintenance_Content, Maintenance_Record_ID, Maintenance_Time*)  PK(Equipment_ID,Maintenance_Time)  Equipment_ID->Equipment(Equipment_ID)
GEN:
  Equipment(equipment_id*, name, model, usage_frequency)  PK(equipment_id)
  UsageRecord(equipment_id*, usage_time*, user*, location)  PK(equipment_id,usage_time,user)  equipment_id->Equipment(equipment_id)
  MaintenanceRecord(equipment_id*, maintenance_time*, maintenance_content, maintenance_personnel*)  PK(equipment_id,maintenance_time,maintenance_personnel)  equipment_id->Equipment(equipment_id)
MATCHED UNDER OTHER NAME: MaintenanceRecord.equipment_id~Maintenance_Record.Equipment_ID, MaintenanceRecord.maintenance_content~Maintenance_Record.Maintenance_Content, MaintenanceRecord.maintenance_personnel~Maintenance_Record.Maintenance_Record_ID, MaintenanceRecord.maintenance_time~Maintenance_Record.Maintenance_Time, UsageRecord.equipment_id~Usage_Record.Equipment_ID, UsageRecord.location~Usage_Record.Usage_Location, UsageRecord.usage_time~Usage_Record.Usage_Time, UsageRecord.user~Usage_Record.User
ERRORS:
  67552f0a13602ec03b41a7b6#0 R gold rule not enforced: PK UsageRecord(equipment_id,usage_time)
  67552f0a13602ec03b41a7b6#1 R gold rule not enforced: PK MaintenanceRecord(equipment_id,maintenance_time)
  67552f0a13602ec03b41a7b6#2 R rule gold forbids: PK UsageRecord(equipment_id,usage_time,user)
  67552f0a13602ec03b41a7b6#3 R rule gold forbids: PK MaintenanceRecord(equipment_id,maintenance_time,maintenance_personnel)

## 53. 67552f0a13602ec03b41a8fa

The code review system allows users to post comments on different applications. Comments can be published by registered users or anonymous users. Each comment must record the following information: publication time, information of the commenter (if it is a registered user, the User ID is recorded; if it is an anonymous user, the contact URL is recorded), and the content of the comment. The system shall ensure that each comment supports storing the content in different formats (such as HTML and Markdown).

GOLD:
  Anonymous_Comment(Comment_Content, Comment_ID*, Contact_URL, Publication_Time, Storage_Format)  PK(Comment_ID)
  User_Information(Address, Contact_Information, Name, User_ID*)  PK(User_ID)
  Normal_Comment(Comment_Content, Comment_ID*, Publication_Time, Storage_Format, User_ID)  PK(Comment_ID)  User_ID->User_Information(User_ID)
GEN:
  users(user_id*)  PK(user_id)
  comments(user_id*, anonymous_contact_url*, publication_time*, content, format)  PK(user_id,anonymous_contact_url,publication_time)  user_id->users(user_id)
MATCHED UNDER OTHER NAME: comments.anonymous_contact_url~Anonymous_Comment.Contact_URL, comments.content~Anonymous_Comment.Comment_Content, comments.format~Anonymous_Comment.Storage_Format, comments.publication_time~Anonymous_Comment.Publication_Time, comments.user_id~Anonymous_Comment.Comment_ID, users.user_id~User_Information.User_ID
ERRORS:
  67552f0a13602ec03b41a8fa#0 T Normal_Comment(Comment_Content, Comment_ID, Publication_Time, Storage_Format, User_ID)
  67552f0a13602ec03b41a8fa#1 C User_Information.Address
  67552f0a13602ec03b41a8fa#2 C User_Information.Contact_Information
  67552f0a13602ec03b41a8fa#3 C User_Information.Name
  67552f0a13602ec03b41a8fa#4 R gold rule not enforced: PK comments(user_id)
  67552f0a13602ec03b41a8fa#5 R rule gold forbids: PK comments(user_id,anonymous_contact_url,publication_time)
  67552f0a13602ec03b41a8fa#6 R rule gold forbids: FK comments(user_id) -> users(user_id)

## 54. 67552f0b13602ec03b41aa64

The database is utilized for managing data on the network cultural relics protection platform. Its primary functions include recording basic relic information, repair history, exhibition information, and environmental monitoring data. Through the management and association of these data, the full lifecycle protection of cultural relics in a digital environment is ensured.

1. Cultural Relic  
   Function: Store basic information of the cultural relic.  
   Fields: Cultural Relic ID, Name, Year, Category, Excavation Site  
   Business Requirement: This data is used to store the basic information of all cultural relics on the platform, such as name and repair history, for the purpose of querying and management.

2. Staff  
   Function: Record information of staff on the cultural relics protection platform.  
   Fields: Staff ID, Name, Phone Number, Gender  
   Business Requirement: This data is used to record information of staff related to cultural relic protection, aiding administrators in tracking staff identity and contact information.

3. Cultural Relic Exhibition  
   Function: Record exhibition information of the cultural relic.  
   Fields: Cultural Relic ID, Exhibition Start Time, Exhibition End Time, Exhibition Location  
   Business Requirement: Record cultural relic exhibition events, including the time and location of the exhibition, facilitating management and querying of the cultural relic's exhibition history.

4. Cultural Relic Repair  
   Function: Record repair history of the cultural relic.  
   Fields: Staff ID, Cultural Relic ID, Repair Start Time, Repair End Time, Repair Method, Notes  
   Business Requirement: Used to record each repair activity of the cultural relic, including repair start and end times, repair method, and repairing staff, aiding cultural relic administrators in tracking the repair history.

5. Cultural Relic Monitoring Record  
   Function: Record environmental monitoring data of the cultural relic.  
   Fields: Cultural Relic ID, Monitoring Time, Person in Charge ID, Temperature, Humidity, Light, Air Quality, Notes  
   Business Requirement: Used to record the environmental data (such as temperature, humidity, light, etc.) of the cultural relic in specific time periods, ensuring the preservation environment of the cultural relic meets standards and documenting monitoring history.

GOLD:
  Cultural_Relic(Category, Cultural_Relic_ID*, Excavation_Site, Last_Repair_Time, Name, Year)  PK(Cultural_Relic_ID)
  Staff(Gender, Name, Phone_Number, Staff_ID*)  PK(Staff_ID)
  Cultural_Relic_Exhibition(Cultural_Relic_ID*, Exhibition_End_Time, Exhibition_Location, Exhibition_Start_Time*)  PK(Cultural_Relic_ID,Exhibition_Start_Time)
  Cultural_Relic_Repair_Record(Cultural_Relic_ID*, Notes, Repair_End_Time, Repair_Method, Repair_Start_Time*, Staff_ID*)  PK(Staff_ID,Cultural_Relic_ID,Repair_Start_Time)  Cultural_Relic_ID->Cultural_Relic(Cultural_Relic_ID); Staff_ID->Staff(Staff_ID)
  Cultural_Relic_Monitoring_Record(Air_Quality, Cultural_Relic_ID*, Humidity, Light, Monitoring_Time*, Notes, Person_In_Charge_ID*, Temperature)  PK(Cultural_Relic_ID,Monitoring_Time,Person_In_Charge_ID)  Cultural_Relic_ID->Cultural_Relic(Cultural_Relic_ID); Person_In_Charge_ID->Staff(Staff_ID)
GEN:
  Cultural_Relics(cultural_relic_id*, name, year, category, excavation_site)  PK(cultural_relic_id)
  Staff(staff_id*, name, phone_number, gender)  PK(staff_id)
  Cultural_Relics_Exhibitions(cultural_relic_id*, exhibition_start_time*, exhibition_end_time, exhibition_location)  PK(cultural_relic_id,exhibition_start_time)  cultural_relic_id->Cultural_Relics(cultural_relic_id)
  Cultural_Relics_Repair(staff_id*, cultural_relic_id*, repair_start_time*, repair_end_time, repair_method, notes)  PK(staff_id,cultural_relic_id,repair_start_time)  staff_id->Staff(staff_id); cultural_relic_id->Cultural_Relics(cultural_relic_id)
  Cultural_Relics_Monitoring_Records(cultural_relic_id*, monitoring_time*, person_in_charge_id*, temperature, humidity, light, air_quality, notes)  PK(cultural_relic_id,monitoring_time,person_in_charge_id)  cultural_relic_id->Cultural_Relics(cultural_relic_id); person_in_charge_id->Staff(staff_id)
MATCHED UNDER OTHER NAME: Cultural_Relics.category~Cultural_Relic.Category, Cultural_Relics.cultural_relic_id~Cultural_Relic.Cultural_Relic_ID, Cultural_Relics.excavation_site~Cultural_Relic.Excavation_Site, Cultural_Relics.name~Cultural_Relic.Name, Cultural_Relics.year~Cultural_Relic.Year, Cultural_Relics_Exhibitions.cultural_relic_id~Cultural_Relic_Exhibition.Cultural_Relic_ID, Cultural_Relics_Exhibitions.exhibition_end_time~Cultural_Relic_Exhibition.Exhibition_End_Time, Cultural_Relics_Exhibitions.exhibition_location~Cultural_Relic_Exhibition.Exhibition_Location, Cultural_Relics_Exhibitions.exhibition_start_time~Cultural_Relic_Exhibition.Exhibition_Start_Time, Cultural_Relics_Monitoring_Records.air_quality~Cultural_Relic_Monitoring_Record.Air_Quality, Cultural_Relics_Monitoring_Records.cultural_relic_id~Cultural_Relic_Monitoring_Record.Cultural_Relic_ID, Cultural_Relics_Monitoring_Records.humidity~Cultural_Relic_Monitoring_Record.Humidity, Cultural_Relics_Monitoring_Records.light~Cultural_Relic_Monitoring_Record.Light, Cultural_Relics_Monitoring_Records.monitoring_time~Cultural_Relic_Monitoring_Record.Monitoring_Time, Cultural_Relics_Monitoring_Records.notes~Cultural_Relic_Monitoring_Record.Notes, Cultural_Relics_Monitoring_Records.person_in_charge_id~Cultural_Relic_Monitoring_Record.Person_In_Charge_ID, Cultural_Relics_Monitoring_Records.temperature~Cultural_Relic_Monitoring_Record.Temperature, Cultural_Relics_Repair.cultural_relic_id~Cultural_Relic_Repair_Record.Cultural_Relic_ID, Cultural_Relics_Repair.notes~Cultural_Relic_Repair_Record.Notes, Cultural_Relics_Repair.repair_end_time~Cultural_Relic_Repair_Record.Repair_End_Time, Cultural_Relics_Repair.repair_method~Cultural_Relic_Repair_Record.Repair_Method, Cultural_Relics_Repair.repair_start_time~Cultural_Relic_Repair_Record.Repair_Start_Time, Cultural_Relics_Repair.staff_id~Cultural_Relic_Repair_Record.Staff_ID
ERRORS:
  67552f0b13602ec03b41aa64#0 C Cultural_Relic.Last_Repair_Time
  67552f0b13602ec03b41aa64#1 R rule gold forbids: FK Cultural_Relics_Exhibitions(cultural_relic_id) -> Cultural_Relics(cultural_relic_id)

## 55. 67552f0a13602ec03b41a913

The enterprise management system is a system used to manage and record basic company information, employee information, department structure, etc. Its core purpose is to help companies effectively manage internal resources, optimize operational processes, and improve management efficiency. Through the system, managers can easily access various basic data of the company, grasp the detailed information of employees, and conduct personnel deployment, salary management, attendance management, etc. In addition, the system can also support functions such as authority management, enterprise goal setting, and employee performance appraisal. Specific functional requirements include: Employee information management: including detailed records of employees' personal information (such as name, gender, age, date of birth, contact information), position, entry time, salary, etc. Department management: manage information of different departments, including department name, department head, department responsibilities, department location, total number of department personnel, etc. Employee and department association: record the department of each employee, and support cross-department employee transfer and department management. Attendance management: record employee attendance, including attendance (punch time, punch type), leave record (leave time, leave type), overtime record (overtime time, overtime type), etc.

GOLD:
  department(department_ID*, department_location, department_name, department_responsibilities, person_in_charge_ID, total_number_of_department_employees)  PK(department_ID)
  employee_attendance(employee_ID, punch_time, punch_type)
  employee(age, contact_information, date_of_birth, department_ID, employee_ID*, gender, name, position, salary, time_of_employment)  PK(employee_ID)  department_ID->department(department_ID)
  employee_transfer_department(employee_ID*, transfer_time*, transfer_in_department_ID, transfer_out_department_ID)  PK(employee_ID,transfer_time)  employee_ID->employee(employee_ID); transfer_in_department_ID->department(department_ID); transfer_out_department_ID->department(department_ID)
  employee_leave(employee_ID*, leave_time*, leave_type)  PK(employee_ID,leave_time)  employee_ID->employee(employee_ID)
  employee_overtime(employee_ID*, overtime*, overtime_type)  PK(employee_ID,overtime)  employee_ID->employee(employee_ID)
GEN:
  department(department_id*, department_name, department_head, department_responsibilities, department_location, total_personnel)  PK(department_id)  department_head->employee(employee_id)
  employee(employee_id*, name, gender, age, date_of_birth, contact_info, position, entry_time, salary, department_id)  PK(employee_id)  department_id->department(department_id)
  attendance(employee_id*, record_date*, punch_time, punch_type, leave_time, leave_type, overtime_time, overtime_type)  PK(employee_id,record_date)  employee_id->employee(employee_id)
MATCHED UNDER OTHER NAME: attendance.employee_id~employee_attendance.employee_ID, attendance.punch_time~employee_attendance.punch_time, attendance.punch_type~employee_attendance.punch_type, department.total_personnel~department.total_number_of_department_employees, employee.contact_info~employee.contact_information
ERRORS:
  67552f0a13602ec03b41a913#0 T employee_transfer_department(employee_ID, transfer_time, transfer_in_department_ID, transfer_out_department_ID)
  67552f0a13602ec03b41a913#1 T employee_leave(employee_ID, leave_time, leave_type)
  67552f0a13602ec03b41a913#2 T employee_overtime(employee_ID, overtime, overtime_type)
  67552f0a13602ec03b41a913#3 C department.person_in_charge_ID
  67552f0a13602ec03b41a913#4 C employee.time_of_employment
  67552f0a13602ec03b41a913#5 R rule gold forbids: FK attendance(employee_id) -> employee(employee_id)

## 56. 67552f0a13602ec03b41a849

The Credit Card Management System for a credit card company requires managing various types of credit cards and associated transactions:
The company issues multiple types of credit cards, each with a unique Card Type Code, Card Type Name, and Annual Fee.
The company has several customers, each identified by a unique Customer ID, Name, ID Number, and Contact Number. Each customer can have multiple credit cards.
Each credit card has a unique Card Number, Card Type Code, Account Opening Date, and Credit Limit. A customer may have several credit cards.
Every transaction made using a credit card must record the Amount, Transaction Time, Transaction Location, and Transaction Type.
The system also tracks repayments made by customers, including the Repayment Amount and Repayment Time.

GOLD:
  Credit_Card_Type(Annual_Fee, Card_Type_Code*, Card_Type_Name)  PK(Card_Type_Code)
  Customer(Contact_Number, Customer_ID*, ID_Number, Name)  PK(Customer_ID)
  Credit_Card(Account_Opening_Date, Card_Number*, Card_Type_Code, Credit_Limit, Customer_ID)  PK(Card_Number)  Card_Type_Code->Credit_Card_Type(Card_Type_Code); Customer_ID->Customer(Customer_ID)
  Transaction(Card_Number*, Customer_ID*, Transaction_Amount, Transaction_Location, Transaction_Time*, Transaction_Type)  PK(Customer_ID,Card_Number,Transaction_Time)  Card_Number->Credit_Card(Card_Number); Customer_ID->Customer(Customer_ID)
  Repayment(Card_Number*, Customer_ID*, Repayment_Amount, Repayment_Time*)  PK(Customer_ID,Card_Number,Repayment_Time)  Card_Number->Credit_Card(Card_Number); Customer_ID->Customer(Customer_ID)
GEN:
  card_type(card_type_code*, card_type_name, annual_fee)  PK(card_type_code)
  customer(customer_id*, name, id_number, contact_number)  PK(customer_id)
  credit_card(card_number*, card_type_code, customer_id, account_opening_date, credit_limit)  PK(card_number)  card_type_code->card_type(card_type_code); customer_id->customer(customer_id)
  transaction(card_number*, transaction_time*, amount, transaction_location, transaction_type)  PK(card_number,transaction_time)  card_number->credit_card(card_number)
  repayment(customer_id*, repayment_time*, repayment_amount)  PK(customer_id,repayment_time)  customer_id->customer(customer_id)
MATCHED UNDER OTHER NAME: card_type.annual_fee~Credit_Card_Type.Annual_Fee, card_type.card_type_code~Credit_Card_Type.Card_Type_Code, card_type.card_type_name~Credit_Card_Type.Card_Type_Name, transaction.amount~Transaction.Transaction_Amount
ERRORS:
  67552f0a13602ec03b41a849#0 C Transaction.Customer_ID
  67552f0a13602ec03b41a849#1 C Repayment.Card_Number
  67552f0a13602ec03b41a849#2 R rule gold forbids: PK transaction(card_number,transaction_time)
  67552f0a13602ec03b41a849#3 R rule gold forbids: PK repayment(customer_id,repayment_time)

## 57. 67552f0b13602ec03b41aacb

In the File/Directory (AbstractFile) module, users can create files or directories. When creating, enter the file ID (FileID) as the Primary key to uniquely identify the file or directory; enter the name (Name) for easy identification; select the type (Type), which can only be a file or directory; the system automatically records the creation time (CreateTime) to save the creation time of the file or directory; the update time (UpdateTime) will be updated when the file or directory information is modified. Users can modify the name and type of the file or directory, and the system will update the update time accordingly.
In the Directory (Folder) module, when users create a directory, they enter the directory ID (FolderID) as the Primary key; associate the file ID (FileID) as the Foreign key to ensure that it is associated with the file or directory in the AbstractFile table; set the child file/directory list (ChildList) and add the ID of the child file or subdirectory to this list; users can add or delete child files/directories, and the system will update the child file/directory list and update the update time. Users can also modify the file ID of the directory, and the system will check the Foreign key association and update the update time.
In the File module, when creating a file, the user enters the file ID (FileID) as the Primary key; enters the name (Name) and selects the type (Type), limiting it to file; enters the file size (FileSize) to indicate the size of the file; the system will record the creation time (CreateTime) and update time (UpdateTime), and update the update time when the file information is modified. The user can modify the file name, type and file size, and the system will update the corresponding information and update the update time. "

GOLD:
  Abstract_File(Creation_Time, File_ID*, Name, Type, Update_Time)  PK(File_ID)
  Directory(Directory_ID*, File_ID, Sub_file_directory_list)  PK(Directory_ID)  File_ID->Abstract_File(File_ID)
  File(Abstract_File_ID, Creation_Time, Directory_ID, File_ID*, File_Size, Name, Type, Update_Time)  PK(File_ID)  Abstract_File_ID->Abstract_File(File_ID); Directory_ID->Directory(Directory_ID)
GEN:
  AbstractFile(FileID*, Name, Type, CreateTime, UpdateTime)  PK(FileID)
  Folder(FolderID*, FileID, ChildList)  PK(FolderID)  FileID->AbstractFile(FileID)
  File(FileID*, Name, Type, FileSize, CreateTime, UpdateTime)  PK(FileID)  FileID->AbstractFile(FileID)
MATCHED UNDER OTHER NAME: AbstractFile.CreateTime~Abstract_File.Creation_Time, AbstractFile.FileID~Abstract_File.File_ID, AbstractFile.Name~Abstract_File.Name, AbstractFile.Type~Abstract_File.Type, AbstractFile.UpdateTime~Abstract_File.Update_Time, File.CreateTime~File.Creation_Time, File.FileID~File.File_ID, File.FileSize~File.File_Size, File.UpdateTime~File.Update_Time, Folder.FileID~Directory.File_ID, Folder.FolderID~Directory.Directory_ID
ERRORS:
  67552f0b13602ec03b41aacb#0 C Directory.Sub_file_directory_list
  67552f0b13602ec03b41aacb#1 C File.Abstract_File_ID
  67552f0b13602ec03b41aacb#2 C File.Directory_ID
  67552f0b13602ec03b41aacb#3 R rule gold forbids: FK File(FileID) -> AbstractFile(FileID)

## 58. 67552f0a13602ec03b41a9ae

The storage management system shall coordinate business processes across departments such as procurement, warehousing, and sales. The procurement department, through procurement personnel, shall be responsible for purchasing solid state drives and storing them in the appropriate warehouse. The warehouse management department shall be responsible for the daily operations of the warehouse, including leasing, managing warehouse personnel, and ensuring the correct storage of solid state drives. The sales department, through sales personnel, shall be responsible for selling solid state drives to customers and arranging shipments. The system shall also store customer information, including name and contact details, to facilitate shipping when sales orders are placed.

GOLD:
  Department(Department_ID*, Department_Name)  PK(Department_ID)
  Solid_State_Disk(Brand, Hard_Disk_ID*, Price, Type)  PK(Hard_Disk_ID)
  Customer(Contact_Information, Customer_ID*, Name)  PK(Customer_ID)
  Employee(Belonging_Department, Employee_ID*, Name, Telephone)  PK(Employee_ID)  Belonging_Department->Department(Department_ID)
  Sales_Order(Order_Amount, Order_ID*, Order_Time, Placing_Customer)  PK(Order_ID)  Placing_Customer->Customer(Customer_ID)
  Purchase_Record(Purchase_Order_ID*, Purchase_Staff, Purchase_Time, Spending_Amount)  PK(Purchase_Order_ID)  Purchase_Staff->Employee(Employee_ID)
  Warehouse(Administrator, Location, Warehouse_ID*, Warehouse_Name)  PK(Warehouse_ID)  Administrator->Employee(Employee_ID)
  Sales_Order_Details(Hard_Disk_ID*, Purchase_Quantity, Sales_Order_ID*)  PK(Sales_Order_ID,Hard_Disk_ID)  Hard_Disk_ID->Solid_State_Disk(Hard_Disk_ID); Sales_Order_ID->Sales_Order(Order_ID)
  Purchase_Order_Details(Hard_Disk_ID*, Purchase_Order_ID*, Purchase_Quantity)  PK(Purchase_Order_ID,Hard_Disk_ID)  Hard_Disk_ID->Solid_State_Disk(Hard_Disk_ID); Purchase_Order_ID->Purchase_Record(Purchase_Order_ID)
  Hard_Disk_Storage(Hard_Disk_ID*, Reserve, Warehouse_ID*)  PK(Hard_Disk_ID,Warehouse_ID)  Hard_Disk_ID->Solid_State_Disk(Hard_Disk_ID); Warehouse_ID->Warehouse(Warehouse_ID)
GEN:
  department(dept_id*, dept_name)  PK(dept_id)
  personnel(personnel_id*, name, role, dept_id)  PK(personnel_id)  dept_id->department(dept_id)
  product(product_id*, product_name, type)  PK(product_id)
  warehouse(warehouse_id*, location, is_leased)  PK(warehouse_id)
  stock(product_id*, warehouse_id*, quantity)  PK(product_id,warehouse_id)  product_id->product(product_id); warehouse_id->warehouse(warehouse_id)
  customer(customer_id*, name, contact_details)  PK(customer_id)
  procurement_order(order_id*, personnel_id, product_id, quantity, warehouse_id, order_date)  PK(order_id)  personnel_id->personnel(personnel_id); product_id->product(product_id); warehouse_id->warehouse(warehouse_id)
  sales_order(order_id*, personnel_id, customer_id, product_id, quantity, order_date)  PK(order_id)  personnel_id->personnel(personnel_id); customer_id->customer(customer_id); product_id->product(product_id)
  shipment(shipment_id*, sales_order_id, customer_id, ship_date)  PK(shipment_id)  sales_order_id->sales_order(order_id); customer_id->customer(customer_id)
MATCHED UNDER OTHER NAME: customer.contact_details~Customer.Contact_Information, department.dept_id~Department.Department_ID, department.dept_name~Department.Department_Name, personnel.dept_id~Employee.Belonging_Department, personnel.name~Employee.Name, personnel.personnel_id~Employee.Employee_ID, procurement_order.order_id~Sales_Order_Details.Sales_Order_ID, procurement_order.product_id~Sales_Order_Details.Hard_Disk_ID, procurement_order.quantity~Sales_Order_Details.Purchase_Quantity, product.product_id~Solid_State_Disk.Hard_Disk_ID, product.type~Solid_State_Disk.Type, sales_order.customer_id~Sales_Order.Placing_Customer, sales_order.order_date~Sales_Order.Order_Time, shipment.shipment_id~Purchase_Record.Purchase_Order_ID, stock.product_id~Purchase_Order_Details.Hard_Disk_ID, stock.quantity~Purchase_Order_Details.Purchase_Quantity, stock.warehouse_id~Purchase_Order_Details.Purchase_Order_ID
ERRORS:
  67552f0a13602ec03b41a9ae#0 T Hard_Disk_Storage(Hard_Disk_ID, Reserve, Warehouse_ID)
  67552f0a13602ec03b41a9ae#1 C Solid_State_Disk.Brand
  67552f0a13602ec03b41a9ae#2 C Solid_State_Disk.Price
  67552f0a13602ec03b41a9ae#3 C Employee.Telephone
  67552f0a13602ec03b41a9ae#4 C Sales_Order.Order_Amount
  67552f0a13602ec03b41a9ae#5 C Purchase_Record.Purchase_Staff
  67552f0a13602ec03b41a9ae#6 C Purchase_Record.Purchase_Time
  67552f0a13602ec03b41a9ae#7 C Purchase_Record.Spending_Amount
  67552f0a13602ec03b41a9ae#8 C Warehouse.Administrator
  67552f0a13602ec03b41a9ae#9 C Warehouse.Warehouse_Name
  67552f0a13602ec03b41a9ae#10 R gold rule not enforced: FK procurement_order(order_id) -> sales_order(order_id)
  67552f0a13602ec03b41a9ae#11 R gold rule not enforced: FK stock(warehouse_id) -> shipment(shipment_id)
  67552f0a13602ec03b41a9ae#12 R rule gold forbids: PK procurement_order(order_id)
  67552f0a13602ec03b41a9ae#13 R rule gold forbids: FK stock(warehouse_id) -> warehouse(warehouse_id)

## 59. 67552f0b13602ec03b41aa9c

The database design of an online bookstore management system includes relations for members, books, orders, and order details. The member table records member ID, username, password, address, postal code, phone number, expenditure, and points. The book table records book ID, type name, book title, author, publisher, publication date, ISBN, and price. The order table records order ID, member ID, sales amount, order date, and shipping date, where the order ID uniquely identifies an order, member ID associates with the member ID in the member table, and the order date must not be later than the shipping date. The order detail table records order ID, book ID, and quantity, describing each book and its quantity in an order. The system implements functions such as order creation, book querying, sales statistics, member spending records, and points calculation through these relations, ensuring data integrity and consistency, and supporting efficient query and management operations.

GOLD:
  Member(Address, Expenditure, Member_ID*, Password, Phone_Number, Points, Postal_Code, Username)  PK(Member_ID)
  Book(Author, Book_ID*, Book_Title, ISBN, Price, Publication_Date, Publisher, Type_Name)  PK(Book_ID)
  Order(Member_ID, Order_Date, Order_ID*, Points, Sales_Amount, Shipping_Date)  PK(Order_ID)  Member_ID->Member(Member_ID)
  Order_Detail(Book_ID*, Order_ID, Sales_Quantity)  PK(Book_ID)  Book_ID->Book(Book_ID); Order_ID->Order(Order_ID)
GEN:
  member(member_id*, username, password, address, postal_code, phone_number, expenditure, points)  PK(member_id)
  book(book_id*, type_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id)
  order(order_id*, member_id, sales_amount, order_date, shipping_date)  PK(order_id)  member_id->member(member_id)
  order_detail(order_id*, book_id*, quantity)  PK(order_id,book_id)  order_id->order(order_id); book_id->book(book_id)
MATCHED UNDER OTHER NAME: order_detail.quantity~Order_Detail.Sales_Quantity
ERRORS:
  67552f0b13602ec03b41aa9c#0 C Order.Points
  67552f0b13602ec03b41aa9c#1 R gold rule not enforced: PK order_detail(book_id)

## 60. 67552f0a13602ec03b41a803

The movie production company needs to manage multiple movie projects, and each project has multiple directors, actors, and producers. The system needs to record each project's name, type, budget, filming time, and relevant personnel information, including name, email, and phone number.


GOLD:
  Movie_Project(Budget, Filming_Time, Project_ID*, Project_Name, Project_Type)  PK(Project_ID)
  Director(Director_ID*, Director_Name, Email, Phone_Number)  PK(Director_ID)
  Actor(Actor_ID*, Actor_Name, Email, Phone_Number)  PK(Actor_ID)
  Producer(Email, Phone_Number, Producer_ID*, Producer_Name)  PK(Producer_ID)
  Director_Participate_Project(Director_ID*, Project_ID*)  PK(Director_ID,Project_ID)  Director_ID->Director(Director_ID); Project_ID->Movie_Project(Project_ID)
  Actor_Participate_Project(Actor_ID*, Project_ID*)  PK(Actor_ID,Project_ID)  Actor_ID->Actor(Actor_ID); Project_ID->Movie_Project(Project_ID)
  Producer_Participate_Project(Producer_ID*, Project_ID*)  PK(Producer_ID,Project_ID)  Producer_ID->Producer(Producer_ID); Project_ID->Movie_Project(Project_ID)
GEN:
  project(project_name*, project_type, budget, filming_time)  PK(project_name)
  person(person_name*, email, phone_number, role*)  PK(person_name,role)
  project_personnel(project_name*, person_name*, role*)  PK(project_name,person_name,role)  project_name->project(project_name); person_name,role->person(person_name,role)
MATCHED UNDER OTHER NAME: person.email~Actor.Email, person.person_name~Actor.Actor_Name, person.phone_number~Actor.Phone_Number, project.budget~Movie_Project.Budget, project.filming_time~Movie_Project.Filming_Time, project.project_name~Movie_Project.Project_Name, project.project_type~Movie_Project.Project_Type
ERRORS:
  67552f0a13602ec03b41a803#0 T Director(Director_ID, Director_Name, Email, Phone_Number)
  67552f0a13602ec03b41a803#1 T Producer(Email, Phone_Number, Producer_ID, Producer_Name)
  67552f0a13602ec03b41a803#2 T Director_Participate_Project(Director_ID, Project_ID)
  67552f0a13602ec03b41a803#3 T Actor_Participate_Project(Actor_ID, Project_ID)
  67552f0a13602ec03b41a803#4 T Producer_Participate_Project(Producer_ID, Project_ID)
  67552f0a13602ec03b41a803#5 C Movie_Project.Project_ID
  67552f0a13602ec03b41a803#6 C Actor.Actor_ID
  67552f0a13602ec03b41a803#7 R rule gold forbids: PK project(project_name)
