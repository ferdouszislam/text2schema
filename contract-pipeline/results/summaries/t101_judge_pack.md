# T101 pack: is the generated schema correct for the requirements?

For each item, read the requirements, the gold schema and the generated schema. The differences list says where the two schemas differ. The requirements are the authority, not gold: gold is one valid design.

- **correct**: each difference is a design choice that the requirements allow, a detail that gold invented, or the same thing under another name.
- **error**: the generated schema has nothing for a table, column or rule that the requirements state or clearly imply, or it has a rule that the requirements contradict (for example a key that allows only one comment per user per post when nothing limits it).

Notation: Table(col, col*) where * marks a primary-key column; PK(...) is the primary key; UQ(...) is a unique key; a->T(b) means column a must be a value of column b in table T (a foreign key).

## 1. 67552f0a13602ec03b41a850

The document management system of a university needs to manage multiple types of documents. Each document type has a unique identifier and name, as well as a version number.
Each document type can have multiple status categories, such as "Lifecycle Status", "Approval Status", etc. Each status category has a corresponding version number and multiple statuses. Each status has a sequence number indicating its position in the process.

Gold schema:
```
  Document_Type(Document_Type_ID*, Name, Version_Number)  PK(Document_Type_ID)
  Status_Category(Name, Status_Category_ID*, Version_Number)  PK(Status_Category_ID)
  Status(Name, Sequence_Number, Status_ID*)  PK(Status_ID)
  Status_Category_Document_Type(Document_Type_ID*, Status_Category_ID*)  PK(Status_Category_ID,Document_Type_ID)  Document_Type_ID->Document_Type(Document_Type_ID); Status_Category_ID->Status_Category(Status_Category_ID)
  Status_Status_Category(Status_Category_ID*, Status_ID*)  PK(Status_ID,Status_Category_ID)  Status_Category_ID->Status_Category(Status_Category_ID); Status_ID->Status(Status_ID)
```
Generated schema:
```
  document_type(type_id*, name, version_number)  PK(type_id)
  status_category(type_id*, category_name*, version_number)  PK(type_id,category_name)  type_id->document_type(type_id)
  status(type_id*, category_name*, status_name*, sequence_number)  PK(type_id,category_name,status_name)  type_id,category_name->status_category(type_id,category_name)
```
Differences:
- T Status_Category_Document_Type(Document_Type_ID, Status_Category_ID)
- T Status_Status_Category(Status_Category_ID, Status_ID)
- C Status_Category.Status_Category_ID
- C Status.Status_ID

## 2. 67552f0b13602ec03b41aaec

The course registration system of a university is designed as follows:
A student has information such as Student ID, Name, Date of Birth, Phone Number, Home Address, and Registration Eligibility.
The university offers multiple courses, each with a Course ID, Course Name, Credits, Instructor, Class Time, and Location.
When a student registers for a course, the system first verifies the legality of the provided information and checks the student's degree examination results to confirm registration eligibility.
The degree examination result information includes Result ID, Student ID, Examination Name, Grade, and Examination Date.
If a student is eligible for registration, the student can select courses and proceed with registration. The registration information includes Student ID, Course ID, Registration Time, and Status.
The system stores the registration information in the database and associates the enrolled students with the corresponding courses.
After registration is completed, the system sends a notification of successful registration to the student and sends the registered courses and student information to the academic staff for subsequent management.

Gold schema:
```
  Student(Date_of_Birth, Home_Address, Name, Phone_Number, Registration_Eligibility, Student_ID*)  PK(Student_ID)
  Course(Class_Location, Class_Time, Course_ID*, Course_Name, Credits, Instructor)  PK(Course_ID)
  Degree_Examination_Result(Examination_Date, Examination_Name, Grade, Result_ID*, Student_ID)  PK(Result_ID)  Student_ID->Student(Student_ID)
  Registration(Course_ID*, Registration_Time, Status, Student_ID*)  PK(Student_ID,Course_ID)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)
```
Generated schema:
```
  Student(student_id*, name, date_of_birth, phone_number, home_address, registration_eligibility)  PK(student_id)
  Course(course_id*, course_name, credits, instructor, class_time, location)  PK(course_id)
  Degree_Examination(result_id*, student_id, examination_name, grade, examination_date)  PK(result_id)  student_id->Student(student_id)
  Registration(student_id*, course_id*, registration_time*, status)  PK(student_id,course_id,registration_time)  student_id->Student(student_id); course_id->Course(course_id)
```
Differences:
- R gold rule not enforced: PK Registration(student_id,course_id)
- R rule gold forbids: PK Registration(student_id,course_id,registration_time)

## 3. 67552f0a13602ec03b41a8a4

A company's workflow management system is as follows:
The system contains multiple organizations, and each organization can initiate multiple processes.
Process information includes Process ID, Parent Process ID (can be null), Organization ID, Process Type, Log Information, Resource ID, Status, Start Time, and End Time.
Each process may generate multiple events. Event information includes Event ID, Process ID, Event Type, Log Information, Status, and Timestamp.     
The system needs to record detailed information for each process and its related events to track the execution of workflows.

Gold schema:
```
  Organization(Organization_ID*, Organization_Name)  PK(Organization_ID)
  Process(End_Time, Log_Information, Organization_ID, Parent_Process_ID, Process_ID*, Process_Type, Resource_ID, Start_Time, Status)  PK(Process_ID)  Organization_ID->Organization(Organization_ID); Parent_Process_ID->Process(Process_ID)
  Event(Event_ID*, Event_Type, Log_Information, Process_ID, Status, Timestamp)  PK(Event_ID)  Process_ID->Process(Process_ID)
```
Generated schema:
```
  organization(organization_id*)  PK(organization_id)
  process(process_id*, parent_process_id, organization_id, process_type, log_information, resource_id, status, start_time, end_time)  PK(process_id)  parent_process_id->process(process_id); organization_id->organization(organization_id)
  event(event_id*, process_id, event_type, log_information, status, timestamp)  PK(event_id)  process_id->process(process_id)
```
Differences:
- C Organization.Organization_Name

## 4. 67552f0a13602ec03b41a95a

This database is used in the death record management module of a medical system, especially community health centers or small hospitals, to record and manage the information of the deceased confirmed by these institutions.

Main functions:

1. Record death information: You can record the personal information of the deceased, including name and unique identification number.

2. Manage inspectors: By recording the identification number of the inspector, you can track which staff member confirmed the death.

3. Update records: Automatically update the last modification time of each record, which helps to track the latest status of the information.

4. Query and statistics: You can query according to the identification number of the deceased or the inspector, and count the death records over a period of time.

Gold schema:
```
  Inspector(Inspector_ID*)  PK(Inspector_ID)
  Death_Record(Death_Record_ID*, Inspector_ID, Last_Modified_Time, Name, Unique_ID)  PK(Death_Record_ID)  Inspector_ID->Inspector(Inspector_ID)
  Confirmed_Death_Record(Death_Record_ID*, Inspector_ID*)  PK(Inspector_ID,Death_Record_ID)  Death_Record_ID->Death_Record(Death_Record_ID); Inspector_ID->Inspector(Inspector_ID)
```
Generated schema:
```
  deceased(deceased_id*, name)  PK(deceased_id)
  death_record(deceased_id*, inspector_id, record_time*, last_modified_time)  PK(deceased_id,record_time)  deceased_id->deceased(deceased_id); inspector_id->inspector(inspector_id)
  inspector(inspector_id*)  PK(inspector_id)
```
Differences:
- C Death_Record.Name
- C Death_Record.Unique_ID
- C Confirmed_Death_Record.Inspector_ID
- R gold rule not enforced: PK death_record(deceased_id)
- R gold rule not enforced: FK deceased(deceased_id) -> death_record(deceased_id)
- R rule gold forbids: PK deceased(deceased_id)
- R rule gold forbids: FK death_record(deceased_id) -> deceased(deceased_id)

## 5. 67552f0b13602ec03b41aaa8

This is a group company business management system. For mall management, the system records basic information of each mall, including unique mall ID, mall name, address, and contact number. For department management, the system records basic information of each department, including unique department ID, department name, location distribution, and contact number. Each mall can contain multiple departments. For employee management, the system records basic information of each employee, including unique employee ID, name, position, phone number, and salary. Each employee can only belong to one department. For manager management, each department has one manager.

Gold schema:
```
  Mall(Address, Contact_number, Mall_ID*, Mall_name)  PK(Mall_ID)
  Department(Contact_number, Department_ID*, Department_name, Location_distribution, Mall_ID, Manager_employee_ID)  PK(Department_ID)  Mall_ID->Mall(Mall_ID); Manager_employee_ID->Employee(Employee_ID)
  Employee(Department_ID*, Employee_ID*, Name, Phone_number, Position, Salary)  PK(Employee_ID,Department_ID)  Department_ID->Department(Department_ID)
```
Generated schema:
```
  mall(mall_id*, mall_name, address, contact_number)  PK(mall_id)
  department(department_id*, department_name, location_distribution, contact_number, mall_id)  PK(department_id)  mall_id->mall(mall_id)
  employee(employee_id*, name, position, phone_number, salary, department_id)  PK(employee_id)  department_id->department(department_id)
```
Differences:
- C Department.Manager_employee_ID
- R rule gold forbids: PK employee(employee_id)

## 6. 67552f0a13602ec03b41a875

This is an e-commerce system used to manage product information, order information, as well as related tax and geographic location data. The system allows adding, editing, and deleting product information, including product title, type, brand, price, image link, and click count. Multiple descriptions can be added to each product, including description content and type.

The system also handles address management, including postal codes, states, and city information, enabling users to select addresses conveniently when placing orders. Tax rates are recorded based on different postal codes and regions to ensure accurate tax calculations.

The system records users’ order information, including order price, tax, total price, order date, customers’ personal information, address information, payment method, and shipping method. It keeps track of products and quantities in each order, supporting detailed query and management of orders.

By analyzing product click counts, the system helps identify user interests and behavior, providing data support for marketing strategies.

Gold schema:
```
  Product(Brand, Click_Count, Image_Link, Price, Product_ID*, Product_Title, Product_Type)  PK(Product_ID)
  Address(City, Postal_Code*, State)  PK(Postal_Code)
  Customer(Customer_ID*, Email, Name, Phone_Number)  PK(Customer_ID)
  Product_Description(Description_Content, Description_ID*, Description_Type, Product_ID)  PK(Description_ID)  Product_ID->Product(Product_ID)
  Tax_Rate(Postal_Code, Tax_Rate, Tax_Rate_ID*)  PK(Tax_Rate_ID)  Postal_Code->Address(Postal_Code)
  Order(Customer_ID, Order_Date, Order_ID*, Order_Price, Payment_Method, Postal_Code, Shipping_Method, Tax, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID); Postal_Code->Address(Postal_Code)
  Order_Detail(Detail_ID*, Order_ID, Product_ID, Quantity)  PK(Detail_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
```
Generated schema:
```
  Product(product_id*, title, type, brand, price, image_link, click_count)  PK(product_id)
  Product_Description(product_id*, description_type*, content)  PK(product_id,description_type)  product_id->Product(product_id)
  Address(postal_code*, state*, city*)  PK(postal_code,state,city); UQ(postal_code)
  Tax_Rate(postal_code*, region*, rate)  PK(postal_code,region)  postal_code->Address(postal_code)
  Order(order_id*, customer_name, customer_address_postal_code, customer_address_state, customer_address_city, payment_method, shipping_method, order_date, order_price, tax, total_price)  PK(order_id)  customer_address_postal_code->Address(postal_code)
  Order_Item(order_id*, product_id*, quantity)  PK(order_id,product_id)  order_id->Order(order_id); product_id->Product(product_id)
```
Differences:
- T Customer(Customer_ID, Email, Name, Phone_Number)
- C Product_Description.Description_ID
- C Tax_Rate.Tax_Rate_ID
- C Order_Detail.Detail_ID
- R rule gold forbids: PK Product_Description(product_id,description_type)
- R rule gold forbids: PK Address(postal_code,state,city)
- R rule gold forbids: PK Order_Item(order_id,product_id)

## 7. 67552f0b13602ec03b41aa5c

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

Gold schema:
```
  User(Associated_Unit, Password, Phone_Number, Role, User_ID*, Username)  PK(User_ID)
  Experimental_Equipment(Acquisition_Time, Device_Category, Device_ID*, Device_Model, Device_Name, Manufacturer, Status)  PK(Device_ID)
  Experimental_Consumables(Category, Consumable_ID*, Consumable_Name, Inventory_Quantity, Status)  PK(Consumable_ID)
  Hazardous_Chemicals(Chemical_ID*, Chemical_Name, Inventory_Quantity, Issuance_Time, Status)  PK(Chemical_ID)
  Experimental_Course(Class_Location, Class_Time, Course_ID*, Course_Name, Participants, Teacher_ID)  PK(Course_ID)  Teacher_ID->User(User_ID)
  User_Usage_of_Equipment(Device_ID*, Usage_Purpose, Usage_Time*, User_ID*)  PK(Device_ID,User_ID,Usage_Time)  Device_ID->Experimental_Equipment(Device_ID); User_ID->User(User_ID)
  User_Purchase_Consumables(Consumable_ID*, Purchase_Time*, User_ID*)  PK(Consumable_ID,User_ID,Purchase_Time)  Consumable_ID->Experimental_Consumables(Consumable_ID); User_ID->User(User_ID)
  User_Purchase_Hazardous_Chemicals(Chemical_ID*, Purchase_Time*, User_ID*)  PK(Chemical_ID,User_ID,Purchase_Time)  Chemical_ID->Hazardous_Chemicals(Chemical_ID); User_ID->User(User_ID)
  User_Participation_in_Course(Course_ID*, Experimental_Course_Grade, Participation_Status, User_ID*)  PK(User_ID,Course_ID)  Course_ID->Experimental_Course(Course_ID); User_ID->User(User_ID)
```
Generated schema:
```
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
```
Differences:
- T User_Participation_in_Course(Course_ID, Experimental_Course_Grade, Participation_Status, User_ID)
- C Hazardous_Chemicals.Issuance_Time
- C Experimental_Course.Participants
- C User_Purchase_Hazardous_Chemicals.Purchase_Time
- R gold rule not enforced: PK usage_records(equipment_id,user_id,usage_time)
- R gold rule not enforced: FK consumable_purchases(purchase_id) -> users(user_id)
- R gold rule not enforced: FK course_registrations(course_id) -> hazardous_chemicals(chemical_id)
- R rule gold forbids: PK consumable_purchases(purchase_id)
- R rule gold forbids: PK course_registrations(course_id,student_id)
- R rule gold forbids: FK course_registrations(course_id) -> courses(course_id)

## 8. 67552f0a13602ec03b41a8ae

This database could be a supply chain management system with the following primary functions:
Region and Country Management: Manage the geographic location information of suppliers and customers, including detailed descriptions of regions and countries. Regions include region names and descriptions, while countries include country names and descriptions.
Product Information Management: Maintain detailed product information such as product name, manufacturer, brand, type, size, and retail price.
Supplier Management: Manage supplier information, including supplier name, address, associated country, contact phone number, and account balance.
Product-Supplier Relationship Management: Manage the supply relationships between products and suppliers, including the quantity of products supplied by suppliers and supply costs.
Customer Management: Manage customer information, including customer name, address, associated country, contact phone number, account balance, and market segment.
Order Management: Manage customer orders, including order status, total price, order date, priority, and handler. The system also details the products included in each order, including quantity, extended price, discount, tax, return indicator, status, shipment date, committed date, receipt date, shipping instructions, and shipping method.
Each supplier and customer is associated with a region.

Gold schema:
```
  Country(Country_Description, Country_ID*, Country_Name)  PK(Country_ID)
  Product(Brand, Manufacturer, Name, Product_ID*, Retail_Price, Size, Type)  PK(Product_ID)
  Region(Country_ID, Region_Description, Region_ID*, Region_Name)  PK(Region_ID)  Country_ID->Country(Country_ID)
  Supplier(Account_Balance, Address, Phone_Number, Region_ID, Supplier_ID*, Supplier_Name)  PK(Supplier_ID)  Region_ID->Region(Region_ID)
  Customer(Account_Balance, Address, Customer_ID*, Market_Segment, Name, Phone_Number, Region_ID)  PK(Customer_ID)  Region_ID->Region(Region_ID)
  Supplier_Supplies_Product(Product_ID*, Supplier_ID*, Supply_Cost, Supply_Quantity)  PK(Product_ID,Supplier_ID)  Product_ID->Product(Product_ID); Supplier_ID->Supplier(Supplier_ID)
  Order(Customer_ID, Handler, Order_Date, Order_ID*, Order_Status, Priority, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Order_Composed_of_Products(Discount, Extended_Price, Order_ID*, Product_ID*, Quantity, Receipt_Date, Return_Indicator, Shipment_Date*, Shipping_Instructions, Shipping_Method, Status, Tax)  PK(Order_ID,Product_ID,Shipment_Date)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
```
Generated schema:
```
  Region(region_id*, region_name, description)  PK(region_id)
  Country(country_id*, country_name, description, region_id)  PK(country_id)  region_id->Region(region_id)
  Product(product_id*, product_name, manufacturer, brand, type, size, retail_price)  PK(product_id)
  Supplier(supplier_id*, supplier_name, address, country_id, contact_phone, account_balance, region_id)  PK(supplier_id)  country_id->Country(country_id); region_id->Region(region_id)
  Product_Supplier(product_id*, supplier_id*, quantity, supply_cost)  PK(product_id,supplier_id)  product_id->Product(product_id); supplier_id->Supplier(supplier_id)
  Customer(customer_id*, customer_name, address, country_id, contact_phone, account_balance, market_segment, region_id)  PK(customer_id)  country_id->Country(country_id); region_id->Region(region_id)
  Order(order_id*, customer_id, order_status, total_price, order_date, priority, handler)  PK(order_id)  customer_id->Customer(customer_id)
  Order_Line(order_id*, product_id*, quantity, extended_price, discount, tax, return_indicator, status, shipment_date, committed_date, receipt_date, shipping_instructions, shipping_method)  PK(order_id,product_id)  order_id->Order(order_id); product_id->Product(product_id)
```
Differences:
- C Region.Country_ID
- R gold rule not enforced: PK Order_Line(order_id,product_id,shipment_date)
- R rule gold forbids: PK Order_Line(order_id,product_id)

## 9. 67552f0a13602ec03b41a7f4

The business requirements description for the analysis and management of real estate sales data are as follows:  
It is necessary to store basic information about properties, such as property ID, address, area, sale price, and sale date. Additionally, details of various analysis reports need to be recorded, including report ID, report date, report type, and analysis results.

Gold schema:
```
  Property_Table(Address, Area, Property_ID*, Sale_Date, Sale_Price)  PK(Property_ID)
  Analysis_Report_Table(Analysis_Results, Property_ID, Report_Date, Report_ID*, Report_Type)  PK(Report_ID)  Property_ID->Property_Table(Property_ID)
```
Generated schema:
```
  properties(property_id*, address, area, sale_price, sale_date)  PK(property_id)
  reports(report_id*, report_date, report_type, analysis_results)  PK(report_id)
```
Differences:
- C Analysis_Report_Table.Property_ID

## 10. 67552f0a13602ec03b41a966

The teaching management system of a university is as follows: The university has multiple departments, with department information including Department ID and Department Name. Each department has several students, with student information including Student ID, Name, Address, Enrollment Year, Date of Birth, and Department ID. The university also has several professors, with professor information including Professor ID, Name, Office Number, Office Start Time, and Office Duration. The university offers multiple courses, with course information including Course ID, Course Name, Semester, Year, Teaching Professor, Class Day, and Course Duration. Students can register for courses, with registration information including Registration Time, Course ID, and Student ID. The system records student registration information and grade information for management and query purposes.

Gold schema:
```
  Student(Address, Date_of_Birth, Department_ID, Enrollment_Year, Name, Student_ID*)  PK(Student_ID)
  Professor(Name, Office_Duration, Office_Number, Office_Start_Time, Professor_ID*)  PK(Professor_ID)
  Course(Class_Day, Course_Duration, Course_ID*, Name, Semester, Teaching_Professor_ID, Year)  PK(Course_ID)  Teaching_Professor_ID->Professor(Professor_ID)
  Course_Registration(Course_ID*, Grade, Registration_Time*, Student_ID*)  PK(Student_ID,Course_ID,Registration_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)
```
Generated schema:
```
  Department(department_id*, department_name)  PK(department_id)
  Student(student_id*, name, address, enrollment_year, date_of_birth, department_id)  PK(student_id)  department_id->Department(department_id)
  Professor(professor_id*, name, office_number, office_start_time, office_duration)  PK(professor_id)
  Course(course_id*, course_name, semester*, year*, teaching_professor, class_day, course_duration)  PK(course_id,semester,year)  teaching_professor->Professor(professor_id)
  Registration(registration_time, course_id, student_id, grade)    student_id->Student(student_id)
```
Differences:
- R gold rule not enforced: PK Course(course_id)
- R gold rule not enforced: PK Registration(student_id,course_id,registration_time)
- R gold rule not enforced: FK Registration(course_id) -> Course(course_id)
- R rule gold forbids: PK Course(course_id,semester,year)

## 11. 67552f0b13602ec03b41aacf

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

Gold schema:
```
  Owner_Table(Contact_Number, Employer, House_Area, Name, Owner_ID*, Room_Number)  PK(Owner_ID)
  Department_Table(Department_Head, Department_ID*, Department_Name, Department_Phone)  PK(Department_ID)
  Employee_Table(Address, Contact_Number, Date_of_Birth, Department_ID, Employee_ID*, Gender, Name, Password, Position)  PK(Employee_ID)  Department_ID->Department_Table(Department_ID)
  Charge_Table(Charge_Amount, Charge_Date*, Charge_Type, Employee_ID, Owner_ID*, Quantity, Room_Number*)  PK(Room_Number,Owner_ID,Charge_Date)  Employee_ID->Employee_Table(Employee_ID); Owner_ID->Owner_Table(Owner_ID)
```
Generated schema:
```
  owner(owner_number*, name, room_number, house_area, work_unit, contact_number)  PK(owner_number); UQ(room_number)
  department(department_number*, department_name, department_head, department_phone)  PK(department_number)
  employee(employee_number*, name, date_of_birth, gender, address, contact_number, department_number, position, password)  PK(employee_number)  department_number->department(department_number)
  charge_record(room_number*, owner_number*, charge_date*, charge_type*, quantity, charge_amount, employee_number, charge_status)  PK(room_number,owner_number,charge_date,charge_type)  employee_number->employee(employee_number)
```
Differences:
- C Owner_Table.Employer
- R gold rule not enforced: PK charge_record(room_number,owner_number,charge_date)
- R gold rule not enforced: FK charge_record(owner_number) -> owner(owner_number)
- R rule gold forbids: UQ owner(room_number)
- R rule gold forbids: PK charge_record(room_number,owner_number,charge_date,charge_type)

## 12. 67552f0a13602ec03b41a7ff

The news publishing company needs to manage the submission, review, and publishing process of news articles. Each reporter can submit multiple articles, and each article needs to be reviewed by an editor. After passing the review, the article is published by a publisher. The system needs to record the submission time, review time, and publishing time of each article, as well as the information of the reporter, editor, and publisher.


Gold schema:
```
  Reporter(Email, Phone, Reporter_ID*, Reporter_Name)  PK(Reporter_ID)
  News_Article(Article_Content, Article_ID*, Article_Title, Publish_Time, Review_Time, Submission_Time)  PK(Article_ID)
  Editor(Editor_ID*, Editor_Name, Email, Phone)  PK(Editor_ID)
  Publisher(Email, Phone, Publisher_ID*, Publisher_Name)  PK(Publisher_ID)
  Article_Reporter_Table(Article_ID*, Reporter_ID*)  PK(Article_ID,Reporter_ID)  Article_ID->News_Article(Article_ID); Reporter_ID->Reporter(Reporter_ID)
  Article_Editor_Table(Article_ID*, Editor_ID*)  PK(Article_ID,Editor_ID)  Article_ID->News_Article(Article_ID); Editor_ID->Editor(Editor_ID)
  Article_Publisher_Table(Article_ID*, Publisher_ID*)  PK(Article_ID,Publisher_ID)  Article_ID->News_Article(Article_ID); Publisher_ID->Publisher(Publisher_ID)
```
Generated schema:
```
  reporter(reporter_id*, name)  PK(reporter_id)
  editor(editor_id*, name)  PK(editor_id)
  publisher(publisher_id*, name)  PK(publisher_id)
  article(article_id*, title, content, reporter_id, editor_id, publisher_id, submission_time, review_time, publishing_time)  PK(article_id)  reporter_id->reporter(reporter_id); editor_id->editor(editor_id); publisher_id->publisher(publisher_id)
```
Differences:
- T Article_Reporter_Table(Article_ID, Reporter_ID)
- T Article_Editor_Table(Article_ID, Editor_ID)
- T Article_Publisher_Table(Article_ID, Publisher_ID)
- C Reporter.Email
- C Reporter.Phone
- C Editor.Email
- C Editor.Phone
- C Publisher.Email
- C Publisher.Phone

## 13. 67552f0a13602ec03b41a801

The broadcasting station requires management of multiple programs, each with multiple hosts and time slots. The system needs to record the name, type, and broadcast time of each program, as well as the information of the hosts and the arrangement of the time slots.

Gold schema:
```
  Program(Program_ID*, Program_Name, Program_Type)  PK(Program_ID)
  Host(Contact_Information, Host_ID*, Name)  PK(Host_ID)
  Host_Program_Assignment(Host_ID*, Program_ID*, Time_Slot*)  PK(Host_ID,Program_ID,Time_Slot)  Host_ID->Host(Host_ID); Program_ID->Program(Program_ID)
```
Generated schema:
```
  Program(program_id*, name, type)  PK(program_id)
  Host(host_id*, name)  PK(host_id)
  TimeSlot(slot_id*, start_time, end_time)  PK(slot_id)
  ProgramHost(program_id*, host_id*)  PK(program_id,host_id)  program_id->Program(program_id); host_id->Host(host_id)
  ProgramSlot(program_id*, slot_id*)  PK(program_id,slot_id)  program_id->Program(program_id); slot_id->TimeSlot(slot_id)
```
Differences:
- C Host.Contact_Information
- C Host_Program_Assignment.Time_Slot
- R rule gold forbids: PK ProgramHost(program_id,host_id)

## 14. 67552f0a13602ec03b41a8e9

A social networking platform manages its users' account information and the interactions among users. Users must provide a username when registering and may optionally provide an email address and phone number. Users can enter their date of birth and upload a personal avatar; the system stores the file path for the avatar. Each user account's creation time and the time of the last information modification are recorded.

Users can post updates on the platform, which may include text, images, or videos. Each update has a posting time and content type. Users can follow each other, with the follow relationship including the follower and the followed, and the follow time is recorded.

Additionally, users can comment on other users' updates. Comment details include the comment content, comment time, and commenter information. 

Gold schema:
```
  User(Avatar_Path, Creation_Time, Date_of_Birth, Email_Address, Last_Modification_Time, Phone_Number, User_ID*, Username)  PK(User_ID)
  Update(Content, Content_Type, Posting_Time, Update_ID*, User_ID)  PK(Update_ID)  User_ID->User(User_ID)
  Follow_Relationship(Follow_Time, Followed_ID*, Follower_ID*)  PK(Follower_ID,Followed_ID)  Followed_ID->User(User_ID); Follower_ID->User(User_ID)
  Comment(Comment_Content, Comment_ID*, Comment_Time, Commenter_ID, Update_ID)  PK(Comment_ID)  Commenter_ID->User(User_ID); Update_ID->Update(Update_ID)
```
Generated schema:
```
  users(username*, email, phone_number, date_of_birth, avatar_path, creation_time, last_modification_time)  PK(username)
  updates(update_id*, user_id, content, content_type, posting_time)  PK(update_id)  user_id->users(username)
  follows(follower_id*, followed_id*, follow_time)  PK(follower_id,followed_id)  follower_id->users(username); followed_id->users(username)
  comments(comment_id*, update_id, commenter_id, content, comment_time)  PK(comment_id)  update_id->updates(update_id); commenter_id->users(username)
```
Differences:
- C User.User_ID
- R rule gold forbids: PK users(username)
- R rule gold forbids: FK updates(user_id) -> users(username)
- R rule gold forbids: FK follows(follower_id) -> users(username)
- R rule gold forbids: FK follows(followed_id) -> users(username)
- R rule gold forbids: FK comments(commenter_id) -> users(username)

## 15. 67552f0b13602ec03b41aadb

The database for an online pharmacy system shall be designed and implemented with the following requirements:

The system shall support customer registration, including filling out customer information, payment methods, and signing an authorization agreement; and login, allowing only registered customers to log in.

The system shall support prescription entry and submission, including filling out doctor information and medication information; and prescription validation, verifying doctor information and sending confirmation requests. The prescription status shall be set to "Invalid Doctor Information", "Invalid Prescription", "Unable to Review", or "Approved for Payment" based on the doctor's response or timeout.

The system shall support medication purchase, automatically calculating medication prices and mailing to customers who have paid.


Gold schema:
```
  Customer(Address, Agreement_Status, Contact_Information, Customer_ID*, Email, Name, Password)  PK(Customer_ID)
  Medication(Dosage, Medication_ID*, Medication_Name, Price, Stock_Quantity)  PK(Medication_ID)
  Payment_Method(Customer_ID*, Payment_Details, Payment_Method_ID*, Payment_Type)  PK(Payment_Method_ID,Customer_ID)  Customer_ID->Customer(Customer_ID)
  Prescription(Customer_ID, Doctor_Contact_Information, Doctor_Hospital, Doctor_Name, Prescription_ID*, Prescription_Status, Submission_Time)  PK(Prescription_ID)  Customer_ID->Customer(Customer_ID)
  Prescription_Medication_Association(Medication_ID*, Prescription_ID*, Quantity)  PK(Prescription_ID,Medication_ID)  Medication_ID->Medication(Medication_ID); Prescription_ID->Prescription(Prescription_ID)
  Order(Customer_ID, Mailing_Address, Order_ID*, Order_Status, Order_Time, Prescription_ID, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID); Prescription_ID->Prescription_Medication_Association(Prescription_ID)
  Verification_Log(Log_ID*, Prescription_ID, Verification_Result, Verification_Time)  PK(Log_ID)  Prescription_ID->Prescription_Medication_Association(Prescription_ID)
```
Generated schema:
```
  Customer(customer_id*, name, email, password_hash, is_registered)  PK(customer_id)
  PaymentMethod(payment_id*, customer_id, card_number, expiry_date)  PK(payment_id)  customer_id->Customer(customer_id)
  AuthorizationAgreement(agreement_id*, customer_id, signed_date)  PK(agreement_id)  customer_id->Customer(customer_id)
  Doctor(doctor_id*, name, license_number)  PK(doctor_id)
  Medication(medication_id*, name, price)  PK(medication_id)
  Prescription(prescription_id*, customer_id, doctor_id, medication_id, submission_time, status)  PK(prescription_id)  customer_id->Customer(customer_id); doctor_id->Doctor(doctor_id); medication_id->Medication(medication_id)
  Purchase(purchase_id*, customer_id, prescription_id, payment_id, purchase_time, total_price, is_mailed)  PK(purchase_id)  customer_id->Customer(customer_id); prescription_id->Prescription(prescription_id); payment_id->PaymentMethod(payment_id)
```
Differences:
- C Customer.Address
- C Customer.Agreement_Status
- C Customer.Contact_Information
- C Medication.Dosage
- C Medication.Stock_Quantity
- C Payment_Method.Payment_Details
- C Payment_Method.Payment_Type
- C Prescription.Doctor_Hospital
- C Prescription.Doctor_Name
- C Prescription_Medication_Association.Quantity
- C Order.Order_Status
- C Verification_Log.Verification_Result
- C Verification_Log.Verification_Time
- R gold rule not enforced: FK AuthorizationAgreement(customer_id) -> Medication(medication_id)
- R gold rule not enforced: FK AuthorizationAgreement(agreement_id) -> Prescription(prescription_id)
- R gold rule not enforced: FK Purchase(prescription_id) -> AuthorizationAgreement(agreement_id)
- R gold rule not enforced: FK Doctor(license_number) -> AuthorizationAgreement(agreement_id)
- R rule gold forbids: PK PaymentMethod(payment_id)
- R rule gold forbids: PK AuthorizationAgreement(agreement_id)
- R rule gold forbids: FK AuthorizationAgreement(customer_id) -> Customer(customer_id)
- R rule gold forbids: FK Prescription(doctor_id) -> Doctor(doctor_id)

## 16. 67552f0b13602ec03b41aa5f

The meteorological information management system is designed to record and manage meteorological station information, historical evolution information, operator information, and audit records. Meteorological station information includes Station ID, Station Type (such as national station, regional station, marine station, sounding station, etc.), Station Name, Latitude, Longitude, Elevation, Geographic Environment Description, Observation Elements List, Observation Instrument Name and Model, Observation Time, Observation Record Medium, Observation Standards, and other relevant information. Historical evolution information includes Change ID, Station ID, Change Type (such as station name, station number, station location, observation elements, observation instruments, observation time, observation record medium, observation standards, etc.), Old Value, New Value, Start Time, End Time, Reason for Change, Operator ID, Operation Time, and Operation Status (such as pending selection, selected, historical data, etc.). Operator information includes Operator ID, Operator Name, Operator Level (such as provincial, city, county), Operator Role (such as system administrator, city and county user, etc.), Operator Email, and Operator Phone. Audit records include Change ID, Operator ID, Audit Time, Audit Status (such as approved, not approved), and Audit Comments. The system shall support operators in making changes to meteorological station information, recording historical evolutions, submitting audit requests, and auditors in reviewing change records and recording audit results. Each meteorological station can have multiple historical evolution records, each of which requires auditing, and each operator can submit multiple change records and participate in audits. The system shall be able to generate station change reports based on historical evolution information and record audit status and operators' operation history.

Gold schema:
```
  Meteorological_Station(Elevation, Geographic_Environment_Description, Latitude, Longitude, Observation_Elements_List, Observation_Instrument_Name_and_Model, Observation_Record_Medium, Observation_Standards, Observation_Time, Station_ID*, Station_Name, Station_Type)  PK(Station_ID)
  Operator(Email, Level, Name, Operator_ID*, Phone, Role)  PK(Operator_ID)
  Historical_Evolution_Information(Belonging_Station_ID, Change_ID*, Change_Type, End_Time, New_Value, Old_Value, Operation_Status, Operation_Time, Operator_ID, Reason_for_Change, Start_Time, Station_ID)  PK(Change_ID)  Belonging_Station_ID->Meteorological_Station(Station_ID)
  Audit_Information(Audit_Comments, Audit_Status, Audit_Time*, Change_ID*, Operator_ID*)  PK(Change_ID,Operator_ID,Audit_Time)  Change_ID->Historical_Evolution_Information(Change_ID); Operator_ID->Operator(Operator_ID)
```
Generated schema:
```
  Meteorological_Station(Station_ID*, Station_Type, Station_Name, Latitude, Longitude, Elevation, Geographic_Environment_Description, Observation_Elements_List, Observation_Instrument_Name, Observation_Instrument_Model, Observation_Time, Observation_Record_Medium, Observation_Standards)  PK(Station_ID)
  Historical_Evolution(Change_ID*, Station_ID, Change_Type, Old_Value, New_Value, Start_Time, End_Time, Reason_for_Change, Operator_ID, Operation_Time, Operation_Status)  PK(Change_ID)  Station_ID->Meteorological_Station(Station_ID); Operator_ID->Operator(Operator_ID)
  Operator(Operator_ID*, Operator_Name, Operator_Level, Operator_Role, Operator_Email, Operator_Phone)  PK(Operator_ID)
  Audit_Record(Change_ID*, Operator_ID*, Audit_Time, Audit_Status, Audit_Comments)  PK(Change_ID,Operator_ID)  Change_ID->Historical_Evolution(Change_ID); Operator_ID->Operator(Operator_ID)
```
Differences:
- C Historical_Evolution_Information.Belonging_Station_ID
- R rule gold forbids: PK Audit_Record(Change_ID,Operator_ID)
- R rule gold forbids: FK Historical_Evolution(Station_ID) -> Meteorological_Station(Station_ID)
- R rule gold forbids: FK Historical_Evolution(Operator_ID) -> Operator(Operator_ID)

## 17. 67552f0b13602ec03b41aa64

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

Gold schema:
```
  Cultural_Relic(Category, Cultural_Relic_ID*, Excavation_Site, Last_Repair_Time, Name, Year)  PK(Cultural_Relic_ID)
  Staff(Gender, Name, Phone_Number, Staff_ID*)  PK(Staff_ID)
  Cultural_Relic_Exhibition(Cultural_Relic_ID*, Exhibition_End_Time, Exhibition_Location, Exhibition_Start_Time*)  PK(Cultural_Relic_ID,Exhibition_Start_Time)
  Cultural_Relic_Repair_Record(Cultural_Relic_ID*, Notes, Repair_End_Time, Repair_Method, Repair_Start_Time*, Staff_ID*)  PK(Staff_ID,Cultural_Relic_ID,Repair_Start_Time)  Cultural_Relic_ID->Cultural_Relic(Cultural_Relic_ID); Staff_ID->Staff(Staff_ID)
  Cultural_Relic_Monitoring_Record(Air_Quality, Cultural_Relic_ID*, Humidity, Light, Monitoring_Time*, Notes, Person_In_Charge_ID*, Temperature)  PK(Cultural_Relic_ID,Monitoring_Time,Person_In_Charge_ID)  Cultural_Relic_ID->Cultural_Relic(Cultural_Relic_ID); Person_In_Charge_ID->Staff(Staff_ID)
```
Generated schema:
```
  Cultural_Relics(cultural_relic_id*, name, year, category, excavation_site)  PK(cultural_relic_id)
  Staff(staff_id*, name, phone_number, gender)  PK(staff_id)
  Cultural_Relics_Exhibitions(cultural_relic_id*, exhibition_start_time*, exhibition_end_time, exhibition_location)  PK(cultural_relic_id,exhibition_start_time)  cultural_relic_id->Cultural_Relics(cultural_relic_id)
  Cultural_Relics_Repair(staff_id*, cultural_relic_id*, repair_start_time*, repair_end_time, repair_method, notes)  PK(staff_id,cultural_relic_id,repair_start_time)  staff_id->Staff(staff_id); cultural_relic_id->Cultural_Relics(cultural_relic_id)
  Cultural_Relics_Monitoring_Records(cultural_relic_id*, monitoring_time*, person_in_charge_id*, temperature, humidity, light, air_quality, notes)  PK(cultural_relic_id,monitoring_time,person_in_charge_id)  cultural_relic_id->Cultural_Relics(cultural_relic_id); person_in_charge_id->Staff(staff_id)
```
Differences:
- C Cultural_Relic.Last_Repair_Time
- R rule gold forbids: FK Cultural_Relics_Exhibitions(cultural_relic_id) -> Cultural_Relics(cultural_relic_id)

## 18. 67552f0a13602ec03b41a8fa

The code review system allows users to post comments on different applications. Comments can be published by registered users or anonymous users. Each comment must record the following information: publication time, information of the commenter (if it is a registered user, the User ID is recorded; if it is an anonymous user, the contact URL is recorded), and the content of the comment. The system shall ensure that each comment supports storing the content in different formats (such as HTML and Markdown).

Gold schema:
```
  Anonymous_Comment(Comment_Content, Comment_ID*, Contact_URL, Publication_Time, Storage_Format)  PK(Comment_ID)
  User_Information(Address, Contact_Information, Name, User_ID*)  PK(User_ID)
  Normal_Comment(Comment_Content, Comment_ID*, Publication_Time, Storage_Format, User_ID)  PK(Comment_ID)  User_ID->User_Information(User_ID)
```
Generated schema:
```
  users(user_id*)  PK(user_id)
  comments(user_id*, anonymous_contact_url*, publication_time*, content, format)  PK(user_id,anonymous_contact_url,publication_time)  user_id->users(user_id)
```
Differences:
- T Normal_Comment(Comment_Content, Comment_ID, Publication_Time, Storage_Format, User_ID)
- C User_Information.Address
- C User_Information.Contact_Information
- C User_Information.Name
- R gold rule not enforced: PK comments(user_id)
- R rule gold forbids: PK comments(user_id,anonymous_contact_url,publication_time)
- R rule gold forbids: FK comments(user_id) -> users(user_id)

## 19. 67552f0a13602ec03b41a7b5

The business requirements for a forest product processing management system are described as follows: This system is mainly used for managing the production operations of forest product processing factories. For workshop management, the system needs to record each workshop's ID, name and address information. Each workshop is equipped with multiple workers, whose information includes worker ID, name and contact number. In their daily work, workers need to record detailed processing information, including raw materials used, processing time, specific product name, production quantity and product quality rating. The system also needs to manage the inventory of raw materials for each workshop, recording the name and real-time inventory quantity of various raw materials. For production quality management, the system will automatically calculate production performance metrics for each workshop based on workers' processing records, including monthly total processing volume, product qualification rate and other assessment indicators. Managers can use this data to understand production status in real time and make adjustments to production planning and quality control.

Gold schema:
```
  Worker(Contact_number, Name, Worker_ID*)  PK(Worker_ID)
  Workshop(Workshop_ID*, Workshop_address, Workshop_name)  PK(Workshop_ID)
  Raw_material(Raw_material_ID*, Raw_material_name)  PK(Raw_material_ID)
  Product(Product_ID*, Product_name)  PK(Product_ID)
  Workshop_raw_material_management(Inventory_quantity, Raw_material_ID*, Workshop_ID*)  PK(Workshop_ID,Raw_material_ID)  Raw_material_ID->Raw_material(Raw_material_ID); Workshop_ID->Workshop(Workshop_ID)
  Product_processing_task(Processing_task_ID*, Processing_time, Product_ID, Product_quality_rating, Production_quantity)  PK(Processing_task_ID)  Product_ID->Product(Product_ID)
  Worker_processing_product(Processing_task_ID*, Worker_ID*)  PK(Processing_task_ID,Worker_ID)  Processing_task_ID->Product_processing_task(Processing_task_ID); Worker_ID->Worker(Worker_ID)
  Raw_materials_involved_in_product_processing(Processing_task_ID*, Raw_material_ID*)  PK(Processing_task_ID,Raw_material_ID)  Processing_task_ID->Product_processing_task(Processing_task_ID); Raw_material_ID->Raw_material(Raw_material_ID)
```
Generated schema:
```
  Workshop(workshop_id*, name, address)  PK(workshop_id)
  Worker(worker_id*, name, contact_number, workshop_id)  PK(worker_id)  workshop_id->Workshop(workshop_id)
  ProcessingRecord(worker_id*, raw_material*, processing_time*, product_name*, production_quantity, quality_rating)  PK(worker_id,processing_time,raw_material,product_name)  worker_id->Worker(worker_id)
  Inventory(workshop_id*, raw_material_name*, quantity)  PK(workshop_id,raw_material_name)  workshop_id->Workshop(workshop_id)
  WorkshopPerformance(workshop_id*, month*, total_volume, qualification_rate)  PK(workshop_id,month)  workshop_id->Workshop(workshop_id)
```
Differences:
- T Raw_material(Raw_material_ID, Raw_material_name)
- T Product(Product_ID, Product_name)
- T Worker_processing_product(Processing_task_ID, Worker_ID)
- T Raw_materials_involved_in_product_processing(Processing_task_ID, Raw_material_ID)
- R gold rule not enforced: PK ProcessingRecord(worker_id)
- R rule gold forbids: FK ProcessingRecord(worker_id) -> Worker(worker_id)

## 20. 67552f0a13602ec03b41a849

The Credit Card Management System for a credit card company requires managing various types of credit cards and associated transactions:
The company issues multiple types of credit cards, each with a unique Card Type Code, Card Type Name, and Annual Fee.
The company has several customers, each identified by a unique Customer ID, Name, ID Number, and Contact Number. Each customer can have multiple credit cards.
Each credit card has a unique Card Number, Card Type Code, Account Opening Date, and Credit Limit. A customer may have several credit cards.
Every transaction made using a credit card must record the Amount, Transaction Time, Transaction Location, and Transaction Type.
The system also tracks repayments made by customers, including the Repayment Amount and Repayment Time.

Gold schema:
```
  Credit_Card_Type(Annual_Fee, Card_Type_Code*, Card_Type_Name)  PK(Card_Type_Code)
  Customer(Contact_Number, Customer_ID*, ID_Number, Name)  PK(Customer_ID)
  Credit_Card(Account_Opening_Date, Card_Number*, Card_Type_Code, Credit_Limit, Customer_ID)  PK(Card_Number)  Card_Type_Code->Credit_Card_Type(Card_Type_Code); Customer_ID->Customer(Customer_ID)
  Transaction(Card_Number*, Customer_ID*, Transaction_Amount, Transaction_Location, Transaction_Time*, Transaction_Type)  PK(Customer_ID,Card_Number,Transaction_Time)  Card_Number->Credit_Card(Card_Number); Customer_ID->Customer(Customer_ID)
  Repayment(Card_Number*, Customer_ID*, Repayment_Amount, Repayment_Time*)  PK(Customer_ID,Card_Number,Repayment_Time)  Card_Number->Credit_Card(Card_Number); Customer_ID->Customer(Customer_ID)
```
Generated schema:
```
  card_type(card_type_code*, card_type_name, annual_fee)  PK(card_type_code)
  customer(customer_id*, name, id_number, contact_number)  PK(customer_id)
  credit_card(card_number*, card_type_code, customer_id, account_opening_date, credit_limit)  PK(card_number)  card_type_code->card_type(card_type_code); customer_id->customer(customer_id)
  transaction(card_number*, transaction_time*, amount, transaction_location, transaction_type)  PK(card_number,transaction_time)  card_number->credit_card(card_number)
  repayment(customer_id*, repayment_time*, repayment_amount)  PK(customer_id,repayment_time)  customer_id->customer(customer_id)
```
Differences:
- C Transaction.Customer_ID
- C Repayment.Card_Number
- R rule gold forbids: PK transaction(card_number,transaction_time)
- R rule gold forbids: PK repayment(customer_id,repayment_time)

## 21. 67552f0a13602ec03b41a82d

The laboratory reagent management department is responsible for managing multiple laboratory reagents, ensuring the accuracy and real-time updates of information such as inventory, usage status, and expiration dates. Each reagent is utilized by multiple laboratories to ensure an orderly distribution and usage process.

Reagent information includes Reagent ID, name, specifications, inventory quantity, and expiration date. Each laboratory has a unique Laboratory ID, name, person in charge, and location. To track the usage of reagents, it is necessary to record each instance of reagent usage, including Usage ID, Reagent ID, Laboratory ID, usage date, user, and usage quantity.

The system shall support querying reagent usage records and inventory status and shall be able to generate statistical reports based on reagents, laboratories, and usage dates, assisting management in timely monitoring of inventory information and reagent usage status. Additionally, the system shall provide alerts for impending reagent expiration to ensure laboratory experiments are not affected.

Gold schema:
```
  Reagent(Expiration_Date, Inventory_Quantity, Reagent_ID*, Reagent_Name, Reagent_Specifications)  PK(Reagent_ID)
  Laboratory(Laboratory_ID*, Laboratory_Location, Laboratory_Name, Laboratory_Person_in_Charge_ID)  PK(Laboratory_ID)
  Personnel(Affiliated_Laboratory_ID, Age, Gender, Name, Personnel_ID*)  PK(Personnel_ID)  Affiliated_Laboratory_ID->Laboratory(Laboratory_ID)
  Reagent_Usage_Record(Reagent_ID*, Usage_Duration, Usage_Personnel_ID*, Usage_Quantity, Usage_Start_Time*)  PK(Reagent_ID,Usage_Personnel_ID,Usage_Start_Time)  Reagent_ID->Reagent(Reagent_ID); Usage_Personnel_ID->Personnel(Personnel_ID)
```
Generated schema:
```
  Reagent(reagent_id*, name, specifications, inventory_quantity, expiration_date)  PK(reagent_id)
  Laboratory(laboratory_id*, name, person_in_charge, location)  PK(laboratory_id)
  UsageRecord(usage_id*, reagent_id, laboratory_id, usage_date, user, usage_quantity)  PK(usage_id)  reagent_id->Reagent(reagent_id); laboratory_id->Laboratory(laboratory_id)
```
Differences:
- T Personnel(Affiliated_Laboratory_ID, Age, Gender, Name, Personnel_ID)
- C Reagent_Usage_Record.Usage_Start_Time
- R rule gold forbids: PK UsageRecord(usage_id)

## 22. 67552f0a13602ec03b41a913

The enterprise management system is a system used to manage and record basic company information, employee information, department structure, etc. Its core purpose is to help companies effectively manage internal resources, optimize operational processes, and improve management efficiency. Through the system, managers can easily access various basic data of the company, grasp the detailed information of employees, and conduct personnel deployment, salary management, attendance management, etc. In addition, the system can also support functions such as authority management, enterprise goal setting, and employee performance appraisal. Specific functional requirements include: Employee information management: including detailed records of employees' personal information (such as name, gender, age, date of birth, contact information), position, entry time, salary, etc. Department management: manage information of different departments, including department name, department head, department responsibilities, department location, total number of department personnel, etc. Employee and department association: record the department of each employee, and support cross-department employee transfer and department management. Attendance management: record employee attendance, including attendance (punch time, punch type), leave record (leave time, leave type), overtime record (overtime time, overtime type), etc.

Gold schema:
```
  department(department_ID*, department_location, department_name, department_responsibilities, person_in_charge_ID, total_number_of_department_employees)  PK(department_ID)
  employee_attendance(employee_ID, punch_time, punch_type)
  employee(age, contact_information, date_of_birth, department_ID, employee_ID*, gender, name, position, salary, time_of_employment)  PK(employee_ID)  department_ID->department(department_ID)
  employee_transfer_department(employee_ID*, transfer_time*, transfer_in_department_ID, transfer_out_department_ID)  PK(employee_ID,transfer_time)  employee_ID->employee(employee_ID); transfer_in_department_ID->department(department_ID); transfer_out_department_ID->department(department_ID)
  employee_leave(employee_ID*, leave_time*, leave_type)  PK(employee_ID,leave_time)  employee_ID->employee(employee_ID)
  employee_overtime(employee_ID*, overtime*, overtime_type)  PK(employee_ID,overtime)  employee_ID->employee(employee_ID)
```
Generated schema:
```
  department(department_id*, department_name, department_head, department_responsibilities, department_location, total_personnel)  PK(department_id)  department_head->employee(employee_id)
  employee(employee_id*, name, gender, age, date_of_birth, contact_info, position, entry_time, salary, department_id)  PK(employee_id)  department_id->department(department_id)
  attendance(employee_id*, record_date*, punch_time, punch_type, leave_time, leave_type, overtime_time, overtime_type)  PK(employee_id,record_date)  employee_id->employee(employee_id)
```
Differences:
- T employee_transfer_department(employee_ID, transfer_time, transfer_in_department_ID, transfer_out_department_ID)
- T employee_leave(employee_ID, leave_time, leave_type)
- T employee_overtime(employee_ID, overtime, overtime_type)
- C department.person_in_charge_ID
- C employee.time_of_employment
- R rule gold forbids: FK attendance(employee_id) -> employee(employee_id)

## 23. 67552f0b13602ec03b41aa24

The online examination system shall include functions such as user management, question bank management, and exam management.
The system shall have different user roles, such as student, teacher, and administrator. Each user shall have a unique ID, real name, contact information, and other details.
The question bank shall contain various questions. Each question shall have a difficulty level, content, options, correct answer, explanation, and belong to a category.
Administrators shall be able to create exams, set the exam name, description, time range, status, and select questions from the question bank to include in the exam, specifying the order of the questions.
Students shall be able to take exams. After submitting answers, the system shall record the exam score and the answer status for each question, including the user's answer and whether it is correct.
The exam score shall include the student's score and submission time.

Gold schema:
```
  Role(Role_ID*, Role_Name)  PK(Role_ID)
  Category(Category_ID*, Category_Name)  PK(Category_ID)
  User(Contact_Information, Name, Role_ID, User_ID*)  PK(User_ID)  Role_ID->Role(Role_ID)
  Question(Category_ID, Content, Correct_Answer, Difficulty_Level, Explanation, Options, Question_ID*)  PK(Question_ID)  Category_ID->Category(Category_ID)
  Exam(Creator_ID, Description, Exam_ID*, Exam_Name, Status, Time_Range)  PK(Exam_ID)  Creator_ID->User(User_ID)
  Exam_Question(Exam_ID*, Question_ID*, Sequence)  PK(Exam_ID,Question_ID)  Exam_ID->Exam(Exam_ID); Question_ID->Question(Question_ID)
  User_Answer_Sheet(Exam_ID*, Score, Student_ID*, Submission_Time)  PK(Student_ID,Exam_ID)  Exam_ID->Exam(Exam_ID); Student_ID->User(User_ID)
```
Generated schema:
```
  users(user_id*, real_name, contact_info, role)  PK(user_id)
  categories(category_id*, category_name)  PK(category_id)
  questions(question_id*, content, options, correct_answer, explanation, difficulty_level, category_id)  PK(question_id)  category_id->categories(category_id)
  exams(exam_id*, exam_name, description, start_time, end_time, status)  PK(exam_id)
  exam_questions(exam_id*, question_id*, question_order)  PK(exam_id,question_id)  exam_id->exams(exam_id); question_id->questions(question_id)
  exam_submissions(exam_id*, user_id*, score, submission_time)  PK(exam_id,user_id)  exam_id->exams(exam_id); user_id->users(user_id)
  question_answers(exam_id*, user_id*, question_id*, user_answer, is_correct)  PK(exam_id,user_id,question_id)  exam_id->exams(exam_id); user_id->users(user_id); question_id->questions(question_id)
```
Differences:
- T Role(Role_ID, Role_Name)
- C Exam.Creator_ID
- C Exam_Question.Sequence

## 24. 67552f0a13602ec03b41a7b6

The business requirements for a company's equipment management system are as follows: The company owns various types of equipment, each with a unique Equipment ID, name, model, and usage frequency. To effectively manage the equipment, the system needs to record each equipment's usage, including usage time, user, and location. It should also track the equipment's maintenance history, including maintenance time, maintenance content, and maintenance personnel. The system must manage equipment information, usage records, and maintenance records to enable querying of equipment usage and maintenance history.

Gold schema:
```
  Equipment(Equipment_ID*, Model, Name)  PK(Equipment_ID)
  Usage_Record(Equipment_ID*, Usage_Location, Usage_Time*, User)  PK(Equipment_ID,Usage_Time)  Equipment_ID->Equipment(Equipment_ID)
  Maintenance_Record(Equipment_ID*, Maintenance_Content, Maintenance_Record_ID, Maintenance_Time*)  PK(Equipment_ID,Maintenance_Time)  Equipment_ID->Equipment(Equipment_ID)
```
Generated schema:
```
  Equipment(equipment_id*, name, model, usage_frequency)  PK(equipment_id)
  UsageRecord(equipment_id*, usage_time*, user*, location)  PK(equipment_id,usage_time,user)  equipment_id->Equipment(equipment_id)
  MaintenanceRecord(equipment_id*, maintenance_time*, maintenance_content, maintenance_personnel*)  PK(equipment_id,maintenance_time,maintenance_personnel)  equipment_id->Equipment(equipment_id)
```
Differences:
- R gold rule not enforced: PK UsageRecord(equipment_id,usage_time)
- R gold rule not enforced: PK MaintenanceRecord(equipment_id,maintenance_time)
- R rule gold forbids: PK UsageRecord(equipment_id,usage_time,user)
- R rule gold forbids: PK MaintenanceRecord(equipment_id,maintenance_time,maintenance_personnel)

## 25. 67552f0a13602ec03b41a83a

Business service company employee assessment management business requirements description:

A business service company needs to manage employee assessments. Employees have employee numbers, names, genders, phone numbers, and positions. Each assessment needs to record the assessment date, assessment content, and assessment score. The company needs to count the monthly assessment scores of each employee for performance appraisal.

Gold schema:
```
  Employee(Employee_ID*, Gender, Name, Phone_Number, Position)  PK(Employee_ID)
  Assessment_Record(Assessment_Content, Assessment_Date, Assessment_ID*, Assessment_Score, Employee_ID)  PK(Assessment_ID)  Employee_ID->Employee(Employee_ID)
  Employee_Monthly_Assessment_Statistics(Average_Score, Employee_ID*, Month*)  PK(Employee_ID,Month)  Employee_ID->Employee(Employee_ID)
```
Generated schema:
```
  Employee(employee_number*, name, gender, phone_number, position)  PK(employee_number)
  Assessment(employee_number*, assessment_date*, assessment_content, assessment_score)  PK(employee_number,assessment_date)  employee_number->Employee(employee_number)
```
Differences:
- T Employee_Monthly_Assessment_Statistics(Average_Score, Employee_ID, Month)
- C Assessment_Record.Assessment_ID
- R rule gold forbids: PK Assessment(employee_number,assessment_date)

## 26. 67552f0a13602ec03b41a8be

With the popularity of football worldwide, an increasing number of football enthusiasts and related organizations (such as football clubs and event organizers) are seeking dedicated social platforms to communicate, interact, participate in activities, track matches, and join memberships. A dedicated football social platform or membership management system can provide users with a centralized and comprehensive way to manage their social activities, match records, player/team profiles, and event interactions.

Such systems are not only suitable for the majority of football fans but can also serve football clubs, sponsors, and event organizers, assisting them in interacting with members, conducting marketing activities, managing event information, and providing personalized services. The main features include:

User registration and personal information management: including user basic information, social information (such as friends relationships), personal interests, etc.
Membership management: allowing fans or users to become members and enjoy specific services, discounts, and activities.
Team management: users can create teams, join teams, and manage team information, etc.
Match management: including match schedules, match timelines, match results, etc.

Gold schema:
```
  General_User_Information(Account, Age, Email, Gender, Name, Password, Phone, User_ID*)  PK(User_ID)
  Member_Information(Member_ID*, Member_Level, Status, Validity_End, Validity_Start)  PK(Member_ID)
  Team_Information(Team_Creation_Time, Team_ID*, Team_Leader_ID, Team_Name, Total_Team_Members)  PK(Team_ID)  Team_Leader_ID->General_User_Information(User_ID)
  Football_Player_Information(Affiliated_Team_ID*, Football_Player_ID*)  PK(Football_Player_ID,Affiliated_Team_ID)  Affiliated_Team_ID->Team_Information(Team_ID); Football_Player_ID->General_User_Information(User_ID)
  Match_Information(Away_Team_ID, Home_Team_ID, Match_ID*, Match_Location, Match_Result, Match_Time)  PK(Match_ID)  Away_Team_ID->Team_Information(Team_ID); Home_Team_ID->Team_Information(Team_ID)
```
Generated schema:
```
  users(user_id*, username, email, registration_date, interests)  PK(user_id)
  friends(user_id*, friend_id*)  PK(user_id,friend_id)  user_id->users(user_id); friend_id->users(user_id)
  clubs(club_id*, club_name, founded_date)  PK(club_id)
  memberships(user_id*, club_id*, start_date, end_date, discount_level)  PK(user_id,club_id)  user_id->users(user_id); club_id->clubs(club_id)
  teams(team_id*, team_name, club_id)  PK(team_id)  club_id->clubs(club_id)
  team_members(team_id*, user_id*, join_date)  PK(team_id,user_id)  team_id->teams(team_id); user_id->users(user_id)
  matches(match_id*, home_team_id, away_team_id, match_date, home_score, away_score, status)  PK(match_id)  home_team_id->teams(team_id); away_team_id->teams(team_id)
  events(event_id*, event_name, organizer_id, event_date)  PK(event_id)  organizer_id->users(user_id)
  event_participants(event_id*, user_id*, join_time)  PK(event_id,user_id)  event_id->events(event_id); user_id->users(user_id)
```
Differences:
- C General_User_Information.Account
- C General_User_Information.Age
- C General_User_Information.Gender
- C General_User_Information.Password
- C General_User_Information.Phone
- C Member_Information.Status
- C Team_Information.Team_Creation_Time
- C Team_Information.Total_Team_Members
- C Match_Information.Match_Location
- R gold rule not enforced: PK memberships(user_id)
- R gold rule not enforced: FK teams(club_id) -> users(user_id)
- R rule gold forbids: FK memberships(user_id) -> users(user_id)

## 27. 67552f0a13602ec03b41a9f6

Business Requirement Description:
The online job recruitment system mainly serves three types of users: job seekers, companies, and administrators. The system provides the following functionalities:
1.User Information Management: Each registered user has a unique user ID, username, password, email, avatar, nickname, registration time, and role.
2.Company Information Management: Each company includes basic information such as company ID, company name, company address, company profile, and contact information.
3.Job Information Management: Companies can post job openings or save matching resumes from users. Users can view detailed job information and submit resumes to the company. Job information includes job ID, title, content, requirements, job category, salary, education level, and work location.
4.Conversation Management: Users can communicate via conversations. Conversation details include conversation ID, message content, and send time.
5.Message Board Management: Users can update the message board with new content. The message board includes message ID, message content, and message time.

Gold schema:
```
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
```
Generated schema:
```
  users(user_id*, username, password, email, avatar, nickname, registration_time, role)  PK(user_id)
  companies(company_id*, company_name, company_address, company_profile, contact_info)  PK(company_id)
  jobs(job_id*, title, content, requirements, job_category, salary, education_level, work_location, company_id)  PK(job_id)  company_id->companies(company_id)
  conversations(conversation_id*, sender_id, receiver_id, message_content, send_time)  PK(conversation_id)  sender_id->users(user_id); receiver_id->users(user_id)
  message_board(message_id*, user_id, message_content, message_time)  PK(message_id)  user_id->users(user_id)
```
Differences:
- T User_and_Conversation(Conversation_ID, Message_Content, Receiver_User_ID, Send_Time, Sender_User_ID)
- T User_and_Message(Message_Content, Message_ID, Message_Time, User_ID)
- T Resume_Submission(Job_Info_ID, Submission_Time, User_ID)
- T Resume_Save(Job_Info_ID, Save_Time, User_ID)
- T Company_and_Job_Info(Company_ID, Content, Education_Level, Job_Category, Job_Info_ID, Requirements, Salary, Title, Work_Location)

## 28. 67552f0b13602ec03b41aab5

The system is a product distribution center information management system. In terms of product management, the system maintains detailed information for each product, including Product ID, Name, Unit Price, Stock Quantity, Unit of Measurement, Category, Description, and Storage Location. In terms of distribution personnel management, the system records basic information for each distribution personnel, including Delivery Personnel ID, Name, Phone, Gender, and Position, to facilitate personnel scheduling. In terms of customer management, the system maintains basic information for customers, including Customer ID, Name, Gender, Age, Phone, and Address, ensuring accurate processing and delivery of orders. In terms of order management, the system records complete information for each order, including Customer ID, Product ID, Order Creation Time, Product Quantity, Total Order Price, Delivery Address, Order Status, Estimated Delivery Time, and Responsible Delivery Personnel ID, enabling comprehensive tracking and management of the order process. Through the collaborative operation of these functional modules, the system achieves precise management of product inventory, automation of order processing, and real-time monitoring of the delivery process.

Gold schema:
```
  Product(Category, Description, Location, Name, Product_ID*, Stock_Quantity, Unit_Price, Unit_of_Measurement)  PK(Product_ID)
  Delivery_Personnel(Delivery_Personnel_ID*, Gender, Name, Phone, Position)  PK(Delivery_Personnel_ID)
  Customer(Address, Age, Customer_ID*, Gender, Name, Phone)  PK(Customer_ID)
  Order(Customer_ID, Delivery_Address, Order_Creation_Time, Order_Number*, Order_Status, Total_Order_Price)  PK(Order_Number)  Customer_ID->Customer(Customer_ID)
  Order_Product(Order_ID*, Product_ID*, Product_Quantity)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_Number); Product_ID->Product(Product_ID)
  Order_Delivery(Delivery_Personnel_ID*, Estimated_Delivery_Time, Order_ID*)  PK(Order_ID,Delivery_Personnel_ID)  Delivery_Personnel_ID->Delivery_Personnel(Delivery_Personnel_ID); Order_ID->Order(Order_Number)
```
Generated schema:
```
  Product(product_id*, name, unit_price, stock_quantity, unit_of_measurement, category, description, storage_location)  PK(product_id)
  DeliveryPersonnel(personnel_id*, name, phone, gender, position)  PK(personnel_id)
  Customer(customer_id*, name, gender, age, phone, address)  PK(customer_id)
  Order(customer_id*, product_id*, order_creation_time*, product_quantity, total_order_price, delivery_address, order_status, estimated_delivery_time, responsible_personnel_id)  PK(customer_id,product_id,order_creation_time)  customer_id->Customer(customer_id); product_id->Product(product_id); responsible_personnel_id->DeliveryPersonnel(personnel_id)
```
Differences:
- T Order_Product(Order_ID, Product_ID, Product_Quantity)
- T Order_Delivery(Delivery_Personnel_ID, Estimated_Delivery_Time, Order_ID)
- R gold rule not enforced: PK Order(product_id)
- R rule gold forbids: PK Order(customer_id,product_id,order_creation_time)
- R rule gold forbids: FK Order(product_id) -> Product(product_id)

## 29. 67552f0b13602ec03b41aa40

"The electronic commerce system shall support user registration and login, product display, shopping cart functionalities, and order management. During registration, users shall provide information such as username, password, and email, and may browse and query products via keyword search or categorization. Each product shall store details including name, description, price, inventory, and the category it belongs to. Users can add desired products to their shopping cart, and the system shall record the quantity of products and allow users to submit their final orders. Orders shall include basic information such as user ID, order amount, order status, and the times when they were created and updated. Administrators can manage products in the backend by adding, removing, modifying, or deleting listings, and can configure homepage carousels and set promotions for popular or recommended products to enhance product promotion and management."

Gold schema:
```
  User(Email, Password, User_ID*, Username)  PK(User_ID)
  Product(Brief_Description, Inventory, Name, Price, Product_ID*)  PK(Product_ID)
  Shopping_Cart(Belonging_User_ID, Creation_Time, Shopping_Cart_ID*)  PK(Shopping_Cart_ID)  Belonging_User_ID->User(User_ID)
  Order(Order_ID*, Order_Status, Order_Time, Ordering_User, Update_Time)  PK(Order_ID)  Ordering_User->User(User_ID)
  Shopping_Cart_Details(Product_ID*, Quantity, Shopping_Cart_ID*)  PK(Shopping_Cart_ID,Product_ID)  Product_ID->Product(Product_ID); Shopping_Cart_ID->Shopping_Cart(Shopping_Cart_ID)
  Order_Details(Order_ID*, Product_ID*, Quantity, Unit_Price)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
```
Generated schema:
```
  users(username*, password, email)  PK(username)
  categories(category_id*, category_name)  PK(category_id)
  products(product_id*, name, description, price, inventory, category_id)  PK(product_id)  category_id->categories(category_id)
  cart_items(username*, product_id*, quantity)  PK(username,product_id)  username->users(username); product_id->products(product_id)
  orders(order_id*, username, order_amount, order_status, created_time, updated_time)  PK(order_id)  username->users(username)
  order_items(order_id*, product_id*, quantity, unit_price)  PK(order_id,product_id)  order_id->orders(order_id); product_id->products(product_id)
  promotions(promotion_id*, product_id, discount_rate)  PK(promotion_id)  product_id->products(product_id)
  carousels(carousel_id*, product_id, display_order)  PK(carousel_id)  product_id->products(product_id)
```
Differences:
- T Shopping_Cart_Details(Product_ID, Quantity, Shopping_Cart_ID)
- C User.User_ID
- C Shopping_Cart.Creation_Time
- R gold rule not enforced: PK cart_items(product_id)
- R rule gold forbids: PK users(username)
- R rule gold forbids: FK cart_items(username) -> users(username)
- R rule gold forbids: FK cart_items(product_id) -> products(product_id)
- R rule gold forbids: FK orders(username) -> users(username)

## 30. 67552f0a13602ec03b41a817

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

Gold schema:
```
  Land(Land_ID*, Land_Location, Total_Land_Area)  PK(Land_ID)
  Project(Project_ID*, Project_Location, Project_Name, Purpose, Responsible_Person)  PK(Project_ID)
  Land_Change(Change_Content, Change_Cost, Change_ID*, Change_Reason, Change_Time, Land_ID)  PK(Change_ID)  Land_ID->Land(Land_ID)
  Land_Usage_Status(Current_Status, Land_ID*, Land_Usage_Area, Project_ID*, Record_Personnel, Record_Time*, Usage_Years)  PK(Land_ID,Project_ID,Record_Time)  Land_ID->Land(Land_ID); Project_ID->Project(Project_ID)
```
Generated schema:
```
  land(land_id*, location, total_area)  PK(land_id)
  project(project_id*, name, location, purpose, responsible_person)  PK(project_id)
  project_land_usage(land_id*, project_id*, usage_start_year*, years_of_usage, used_area, current_status, recorded_by, recorded_time)  PK(land_id,project_id,usage_start_year)  land_id->land(land_id); project_id->project(project_id)
  land_change(land_id*, change_time*, change_content, change_reason, cost)  PK(land_id,change_time)  land_id->land(land_id)
```
Differences:
- C Land_Change.Change_ID
- C Land_Usage_Status.Record_Personnel
- R gold rule not enforced: PK project_land_usage(land_id,project_id,recorded_time)
- R rule gold forbids: PK project_land_usage(land_id,project_id,usage_start_year)
- R rule gold forbids: PK land_change(land_id,change_time)

## 31. 67552f0a13602ec03b41a8f8

Business Requirements Description:
This database is used for managing and storing multi-language resources, such as an internationalization (i18n) and localization (l10n) management platform. The main features of the system are:
1.Multi-Language Resource Management: Storing and managing multi-language resource files for different applications. It tracks each resource file’s ID, path, base name, language and region information, as well as its version.
2.Application Management: Managing different applications, including application ID and name.
3.Language and Region Information Management: Managing detailed information about languages and regions, including ISO codes and names. It supports multiple languages and regions to ensure the accuracy and completeness of resource files.
4.Resource Key-Value Pair Management: Managing keys and values within resource files. A resource key includes key ID, key name, and key version. A resource value includes value ID, value content, and version. A resource file can correspond to multiple resource keys, and each resource key can have multiple resource values.
5.Country Information Management: Managing country information, including country names and ISO codes, to further categorize and manage region-specific resource files.
This system is designed to manage multi-language resource files, handle the relationships between applications, languages, and regions, manage resource keys and values, and facilitate version control. It is mainly used to support the development and maintenance of multi-language applications.

Gold schema:
```
  Language(ISO_code, language_ID*, language_name)  PK(language_ID)
  Country(ISO_code, country_ID*, country_name)  PK(country_ID)
  Application(application_ID*, application_name)  PK(application_ID)
  Region(ISO_code, country_ID, region_ID*, region_name)  PK(region_ID)  country_ID->Country(country_ID)
  Resource_File(application_ID, base_name, path, resource_file_ID*, version)  PK(resource_file_ID)  application_ID->Application(application_ID)
  Application_and_Language(application_ID*, language_ID*)  PK(application_ID,language_ID)  application_ID->Application(application_ID); language_ID->Language(language_ID)
  Language_and_Region(language_ID*, region_ID*)  PK(language_ID,region_ID)  language_ID->Language(language_ID); region_ID->Region(region_ID)
  Resource_Key(key_ID*, key_name, resource_file_ID, version)  PK(key_ID)  resource_file_ID->Resource_File(resource_file_ID)
  Resource_Value(key_ID, value_ID*, value_content, version)  PK(value_ID)  key_ID->Resource_Key(key_ID)
```
Generated schema:
```
  application(application_id*, application_name)  PK(application_id)
  language(language_iso_code*, language_name)  PK(language_iso_code)
  region(region_iso_code*, region_name)  PK(region_iso_code)
  country(country_iso_code*, country_name)  PK(country_iso_code)
  resource_file(file_id*, file_path, base_name, language_iso_code, region_iso_code, version, application_id)  PK(file_id)  language_iso_code->language(language_iso_code); region_iso_code->region(region_iso_code); application_id->application(application_id)
  resource_key(key_id*, key_name, key_version, file_id)  PK(key_id)  file_id->resource_file(file_id)
  resource_value(value_id*, value_content, value_version, key_id)  PK(value_id)  key_id->resource_key(key_id)
```
Differences:
- T Application_and_Language(application_ID, language_ID)
- T Language_and_Region(language_ID, region_ID)
- C Language.language_ID
- C Country.country_ID
- C Region.country_ID
- C Region.region_ID
- R rule gold forbids: PK language(language_iso_code)
- R rule gold forbids: PK region(region_iso_code)
- R rule gold forbids: PK country(country_iso_code)

## 32. 67552f0b13602ec03b41ab2c

Business Requirements:
1.Customer: Each customer needs to record basic information, including Customer ID, Name, Phone, and Address.
2.Sales Order: Each customer can have multiple sales orders. Each sales order contains Order ID, Customer ID, Pizza ID, Quantity, Expected Delivery Date, and Order Status.
3.Pizza: Each type of pizza needs to record Pizza ID, Flavor, Ingredients, and Stock. Pizza ID is the Primary key used to uniquely identify each pizza.
4.Production Plan: A production plan is generated based on sales orders. Each production plan records Order ID, Pizza ID, Production Sequence, and Production Quantity.
5.Income/Expenditure: Records each income or expenditure. The record includes Record ID, Type (Income or Expenditure), Amount, Time, Description, and the related Pizza ID. Each income/expenditure record can be associated with multiple pizzas, for tracking and analyzing financial data related to pizzas.
6.Delivery Content: Records the delivery information for each order, including Record ID, Order ID, Delivery Time, and Delivery Status. Each delivery record is associated with a sales order and records the delivery details.



Gold schema:
```
  Customer(Address, Customer_ID*, Name, Phone)  PK(Customer_ID)
  Pizza(Flavor, Ingredients, Pizza_ID*, Stock)  PK(Pizza_ID)
  Sales_Order(Customer_ID, Expected_Delivery_Date, Order_ID*, Status)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Income_Expenditure(Amount, Description, Pizza_ID, Record_ID*, Time, Type)  PK(Record_ID)  Pizza_ID->Pizza(Pizza_ID)
  Production_Plan(Order_ID*, Pizza_ID*, Production_Quantity, Production_Sequence)  PK(Order_ID,Pizza_ID)  Order_ID->Sales_Order(Order_ID); Pizza_ID->Pizza(Pizza_ID)
  Delivery_Content(Delivery_Time, Order_ID, Record_ID*, Status)  PK(Record_ID)  Order_ID->Sales_Order(Order_ID)
```
Generated schema:
```
  Customer(customer_id*, name, phone, address)  PK(customer_id)
  SalesOrder(order_id*, customer_id, pizza_id*, quantity, expected_delivery_date, order_status)  PK(order_id,pizza_id)  customer_id->Customer(customer_id); pizza_id->Pizza(pizza_id)
  Pizza(pizza_id*, flavor, ingredients, stock)  PK(pizza_id)
  ProductionPlan(order_id*, pizza_id*, production_sequence*, production_quantity)  PK(order_id,pizza_id,production_sequence)  order_id,pizza_id->SalesOrder(order_id,pizza_id)
  IncomeExpenditure(record_id*, type, amount, time, description, pizza_id)  PK(record_id)  pizza_id->Pizza(pizza_id)
  DeliveryContent(record_id*, order_id, delivery_time, delivery_status)  PK(record_id)
```
Differences:
- R gold rule not enforced: PK SalesOrder(order_id)
- R gold rule not enforced: PK ProductionPlan(order_id,pizza_id)
- R gold rule not enforced: FK ProductionPlan(order_id) -> SalesOrder(order_id)
- R gold rule not enforced: FK ProductionPlan(pizza_id) -> Pizza(pizza_id)
- R gold rule not enforced: FK DeliveryContent(order_id) -> SalesOrder(order_id)
- R rule gold forbids: PK ProductionPlan(order_id,pizza_id,production_sequence)

## 33. 67552f0a13602ec03b41a803

The movie production company needs to manage multiple movie projects, and each project has multiple directors, actors, and producers. The system needs to record each project's name, type, budget, filming time, and relevant personnel information, including name, email, and phone number.


Gold schema:
```
  Movie_Project(Budget, Filming_Time, Project_ID*, Project_Name, Project_Type)  PK(Project_ID)
  Director(Director_ID*, Director_Name, Email, Phone_Number)  PK(Director_ID)
  Actor(Actor_ID*, Actor_Name, Email, Phone_Number)  PK(Actor_ID)
  Producer(Email, Phone_Number, Producer_ID*, Producer_Name)  PK(Producer_ID)
  Director_Participate_Project(Director_ID*, Project_ID*)  PK(Director_ID,Project_ID)  Director_ID->Director(Director_ID); Project_ID->Movie_Project(Project_ID)
  Actor_Participate_Project(Actor_ID*, Project_ID*)  PK(Actor_ID,Project_ID)  Actor_ID->Actor(Actor_ID); Project_ID->Movie_Project(Project_ID)
  Producer_Participate_Project(Producer_ID*, Project_ID*)  PK(Producer_ID,Project_ID)  Producer_ID->Producer(Producer_ID); Project_ID->Movie_Project(Project_ID)
```
Generated schema:
```
  project(project_name*, project_type, budget, filming_time)  PK(project_name)
  person(person_name*, email, phone_number, role*)  PK(person_name,role)
  project_personnel(project_name*, person_name*, role*)  PK(project_name,person_name,role)  project_name->project(project_name); person_name,role->person(person_name,role)
```
Differences:
- T Director(Director_ID, Director_Name, Email, Phone_Number)
- T Producer(Email, Phone_Number, Producer_ID, Producer_Name)
- T Director_Participate_Project(Director_ID, Project_ID)
- T Actor_Participate_Project(Actor_ID, Project_ID)
- T Producer_Participate_Project(Producer_ID, Project_ID)
- C Movie_Project.Project_ID
- C Actor.Actor_ID
- R rule gold forbids: PK project(project_name)

## 34. 67552f0a13602ec03b41a810

The system manages the copyright information of movies, primarily including key data such as movies, copyright holders, and licenses. The Movie table records the basic information of a movie, comprising "Movie ID,""Name,""Type," and "Release Date." The Copyright Holder table is used to record detailed information of copyright holders, including "Holder ID,""Name,""Email," and "Phone." The License table uses "License ID" as the Primary key, linked to "Movie ID" (Foreign key, referencing the Movie table) and "Holder ID" (Foreign key, referencing the Copyright Holder table), documenting the type of license, start time, and end time, clarifying the licensing relationship between copyright holders and movies. The entire system effectively manages the movie's copyright holdings, licensing periods, and related holder information, ensuring the compliance and transparency of copyrights.


Gold schema:
```
  Movie(Movie_ID*, Movie_Name, Movie_Type, Release_Date)  PK(Movie_ID)
  Copyright_Holder(Email, Holder_ID*, Holder_Name, Phone)  PK(Holder_ID)
  License_Movie(End_Time, Holder_ID*, License_Type, Movie_ID*, Start_Time)  PK(Movie_ID,Holder_ID)  Holder_ID->Copyright_Holder(Holder_ID); Movie_ID->Movie(Movie_ID)
```
Generated schema:
```
  Movie(Movie_ID*, Name, Type, Release_Date)  PK(Movie_ID)
  Copyright_Holder(Holder_ID*, Name, Email, Phone)  PK(Holder_ID)
  License(License_ID*, Movie_ID, Holder_ID, License_Type, Start_Time, End_Time)  PK(License_ID)  Movie_ID->Movie(Movie_ID); Holder_ID->Copyright_Holder(Holder_ID)
```
Differences:
- R gold rule not enforced: PK License(Movie_ID,Holder_ID)

## 35. 67552f0b13602ec03b41aaa4

"The system is required to routinely record patients' vital signs, including temperature, blood pressure, heart rate, and other data, generating a unique log ID and record time for each entry. These vital signs will be formatted and stored in a log file. If any vital sign exceeds the preset normal range, the system will send an alert message, including alert ID, patient ID, abnormal vital signs, alert time, and alert content. The preset normal ranges are maintained by doctors, and the system will save these normal range details for comparison."

Gold schema:
```
  Patient(Age, Contact_Number, Emergency_Contact_Number, Name, Patient_ID*)  PK(Patient_ID)
  Medical_Record(Blood_Pressure, Heart_Rate, Patient_ID, Record_ID*, Record_Time, Temperature)  PK(Record_ID)  Patient_ID->Patient(Patient_ID)
  Alert_Record(Abnormal_Record_ID, Alert_Content, Alert_ID*, Alert_Time)  PK(Alert_ID)  Abnormal_Record_ID->Medical_Record(Record_ID)
```
Generated schema:
```
  vital_sign_log(log_id*, record_time, patient_id, temperature, blood_pressure, heart_rate, other_data)  PK(log_id)
  alert(alert_id*, patient_id, abnormal_vital_signs, alert_time, alert_content)  PK(alert_id)
  normal_range(doctor_id*, vital_type*, min_value, max_value)  PK(doctor_id,vital_type)
```
Differences:
- T Patient(Age, Contact_Number, Emergency_Contact_Number, Name, Patient_ID)
- R gold rule not enforced: FK alert(abnormal_vital_signs) -> vital_sign_log(log_id)

## 36. 67552f0a13602ec03b41a9c9

The following is a description of the business requirements for a supply chain management system database:

The system is a supply chain management system designed to integrate and manage key data related to suppliers, warehouses, employees, projects, parts, supplies, inventory, and other aspects to facilitate efficient supply chain operations. The system includes multiple modules such as supplier management, warehouse management, employee management, project management, part management, supply management, inventory management, and employee work management.

The supplier module records basic information about suppliers, including supplier ID, address, and phone number. The supplier ID serves as the Primary key to ensure the uniqueness of each supplier's information. The relationship between suppliers and projects is established through the "Supplier Supplies Project" relationship, which records specific supply details provided by suppliers for projects, such as supply quantity, start time, and end time.

The warehouse module records basic information about warehouses, such as warehouse ID, area, person in charge, and phone number. The warehouse ID serves as the Primary key to ensure the uniqueness of warehouse information. The relationship between warehouses and parts is established through the "Warehouse Inventory Parts" relationship, which records the inventory quantity of parts in each warehouse and links to the part information table through Foreign key. Warehouses are also associated with employees through the "Employee Work Management" module, which records the working relationship between employees and warehouses.

The employee module manages employee information, including employee ID, name, age, job title, and work location. The employee ID serves as the Primary key to uniquely identify each employee. The association between employees and warehouses is achieved through the work location field, indicating the specific warehouse where an employee works.

The project module records basic information about projects, including project ID, budget, and start date. The project ID serves as the Primary key to ensure the uniqueness of projects. The relationship between projects and parts is established through the "Project Requires Parts" relationship, which records the required parts and quantities for each project. Projects are also associated with suppliers through the "Supplier Supplies Project" relationship, managing the materials provided by suppliers for projects.

The part module records information about parts, such as part ID, name, specification, description, and unit price. The part ID serves as the Primary key to ensure the uniqueness of part information. The relationship between parts and warehouses is established through the "Warehouse Inventory Parts" relationship, which records the inventory quantity of parts in warehouses and is associated with the warehouse table through Foreign key.


Gold schema:
```
  Supplier(Address, Phone_Number, Supplier_ID*)  PK(Supplier_ID)
  Project(Budget, Project_ID*, start_Date)  PK(Project_ID)
  Part(Description, Name, Part_ID*, Specification, Unit_Price)  PK(Part_ID)
  Supplier_Supply_Project(End_Time, Project_ID*, Start_Time, Supplier_ID*)  PK(Supplier_ID,Project_ID)  Project_ID->Project(Project_ID); Supplier_ID->Supplier(Supplier_ID)
  Supplier_Supply_Part(Part_ID*, Supplier_ID*, Supply_Quantity)  PK(Supplier_ID,Part_ID)  Part_ID->Part(Part_ID); Supplier_ID->Supplier(Supplier_ID)
  Project_Requires_Parts(Part_ID*, Project_ID*, Quantity)  PK(Project_ID,Part_ID)  Part_ID->Part(Part_ID); Project_ID->Project(Project_ID)
  Warehouse(Area, Person_in_Charge, Phone_Number, Warehouse_ID*)  PK(Warehouse_ID)  Person_in_Charge->Employee(Employee_ID)
  Employee(Age, Employee_ID*, Job_Title, Name, Work_Location)  PK(Employee_ID)  Work_Location->Warehouse(Warehouse_ID)
  Warehouse_Inventory_Parts(Inventory_Quantity, Part_ID*, Warehouse_ID*)  PK(Warehouse_ID,Part_ID)  Part_ID->Part(Part_ID); Warehouse_ID->Warehouse(Warehouse_ID)
```
Generated schema:
```
  Supplier(supplier_id*, address, phone_number)  PK(supplier_id)
  Warehouse(warehouse_id*, area, person_in_charge, phone_number)  PK(warehouse_id)
  Employee(employee_id*, name, age, job_title, work_location)  PK(employee_id)  work_location->Warehouse(warehouse_id)
  Project(project_id*, budget, start_date)  PK(project_id)
  Part(part_id*, name, specification, description, unit_price)  PK(part_id)
  Supplier_Supplies_Project(supplier_id*, project_id*, supply_quantity, start_time, end_time)  PK(supplier_id,project_id)  supplier_id->Supplier(supplier_id); project_id->Project(project_id)
  Warehouse_Inventory_Parts(warehouse_id*, part_id*, inventory_quantity)  PK(warehouse_id,part_id)  warehouse_id->Warehouse(warehouse_id); part_id->Part(part_id)
  Project_Requires_Parts(project_id*, part_id*, required_quantity)  PK(project_id,part_id)  project_id->Project(project_id); part_id->Part(part_id)
```
Differences:
- T Supplier_Supply_Part(Part_ID, Supplier_ID, Supply_Quantity)
- R gold rule not enforced: FK Warehouse(person_in_charge) -> Employee(employee_id)

## 37. 67552f0a13602ec03b41a85a

Business Requirements Description:
A weather forecasting system is used to store and manage weather forecast data for different cities. The system should record basic city information, including city name, longitude, latitude, country, population, and timezone. The system should also store daily weather forecast data for each city, including date, sunrise and sunset times, temperature at different times of the day, “feels like” temperature, atmospheric pressure, humidity, wind speed, wind direction, cloud cover, and precipitation probability. Additionally, the weather type should include a main description, detailed description, and icon.

Gold schema:
```
  City(city_ID*, city_name, country, latitude, longitude, population, timezone)  PK(city_ID)
  Weather_Description(detailed_description, icon, main_description, weather_type_ID*)  PK(weather_type_ID)
  Weather_Forecast(afternoon_temperature, atmospheric_pressure, city_ID, cloud_cover, date, feels_like_temperature, forecast_ID*, humidity, morning_temperature, noon_temperature, precipitation_probability, sunrise_time, sunset_time, weather_type_ID, wind_direction, wind_speed)  PK(forecast_ID)  city_ID->City(city_ID); weather_type_ID->Weather_Description(weather_type_ID)
```
Generated schema:
```
  City(city_name*, longitude, latitude, country, population, timezone)  PK(city_name)
  Weather_Forecast(city_name*, date*, sunrise_time, sunset_time, temp_morning, temp_day, temp_evening, temp_night, feels_like_morning, feels_like_day, feels_like_evening, feels_like_night, pressure, humidity, wind_speed, wind_direction, cloud_cover, precipitation_probability, weather_main, weather_description, weather_icon)  PK(city_name,date)  city_name->City(city_name)
```
Differences:
- T Weather_Description(detailed_description, icon, main_description, weather_type_ID)
- C City.city_ID
- C Weather_Forecast.forecast_ID
- C Weather_Forecast.noon_temperature
- R rule gold forbids: PK City(city_name)
- R rule gold forbids: PK Weather_Forecast(city_name,date)
- R rule gold forbids: FK Weather_Forecast(city_name) -> City(city_name)

## 38. 67552f0a13602ec03b41a8b5

The following is the database requirements analysis for the customer order management system: The system involves the management of customers, orders, order items, and quotations, including the roles of users in customer order creation and quotation.

First, there is the customer (Customer ID, Creation Time, Update Time, Deletion Time, Email, Name) entity, which records the detailed information of the customer. Customer ID serves as the Primary key, while Email and Name serve as the basic contact information of the customer. The customer table ensures that each customer's record is complete, including the creation, update, and deletion times of the customer.

The order (Order ID, Creation Time, Update Time, Deletion Time, Order Description, Delivery Date, Invoice Number, Currency Type, Order Number, Creator User ID, Customer ID) entity records the detailed information of the order. Each order is identified by the Order ID as the Primary key, and the Creator User ID and Customer ID are associated with the user table and customer table, ensuring the relationship between the order creator and the customer. The order table also records important information such as the delivery date and invoice number of the order.

The order item (Order Item ID, Creation Time, Update Time, Deletion Time, Description, Quantity, Unit, Unit Price, Order ID) entity records the specific items under each order, and each order can contain multiple order items. The order item is associated with the order table through a Foreign key, ensuring that each order item belongs to a specific order.

The user (User ID, Creation Time, Update Time, Deletion Time, Email, Username, Password) entity records all user information in the system, including the basic information and authentication information of the user. The user table is the creator of orders and quotations, managing the interaction between customers and orders.

In addition, the user creates orders for customers (Order ID, Customer ID) relationship table represents the many-to-many relationship between users and customers. A user can create multiple orders for a customer, and each customer can also have orders created by multiple users.

The order items of an order (Order Item ID, Order ID) relationship table is used to record the multiple order items contained in each order, ensuring that each order item is associated with a specific order in the order table.

The user quotes for customers (Quotation ID, Customer ID) relationship table records the quotation information provided by users to customers, representing the many-to-many relationship between users and customers.

These designs ensure that the system can effectively manage the relationships between customers, orders, order items, and quotations, and support the role of users in the order creation and quotation process.


Gold schema:
```
  Customer(Creation_Time, Customer_ID*, Deletion_Time, Email, Name, Update_Time)  PK(Customer_ID)
  User(Creation_Time, Deletion_Time, Email, Password, Update_Time, User_ID*, Username)  PK(User_ID)
  Order(Creation_Time, Creator_User_ID, Currency_Type, Customer_ID, Deletion_Time, Delivery_Date, Invoice_Number, Order_Description, Order_ID*, Order_Number, Update_Time)  PK(Order_ID)  Creator_User_ID->User(User_ID); Customer_ID->Customer(Customer_ID)
  Quotation(Creation_Time, Creator_User_ID, Customer_ID, Deletion_Time, Description, Quotation_ID*, Quotation_Number, Update_Time)  PK(Quotation_ID)  Creator_User_ID->User(User_ID); Customer_ID->Customer(Customer_ID)
  Order_Item(Creation_Time, Deletion_Time, Description, Order_ID, Order_Item_ID*, Quantity, Unit, Unit_Price, Update_Time)  PK(Order_Item_ID)  Order_ID->Order(Order_ID)
```
Generated schema:
```
  customer(customer_id*, creation_time, update_time, deletion_time, email, name)  PK(customer_id)
  order(order_id*, creation_time, update_time, deletion_time, order_description, delivery_date, invoice_number, currency_type, order_number, creator_user_id, customer_id)  PK(order_id)  creator_user_id->user(user_id); customer_id->customer(customer_id)
  order_item(order_item_id*, creation_time, update_time, deletion_time, description, quantity, unit, unit_price, order_id)  PK(order_item_id)  order_id->order(order_id)
  user(user_id*, creation_time, update_time, deletion_time, email, username, password)  PK(user_id)
  user_customer_order(order_id*, customer_id*)  PK(order_id,customer_id)  order_id->order(order_id); customer_id->customer(customer_id)
  order_item_order(order_item_id*, order_id*)  PK(order_item_id,order_id)  order_item_id->order_item(order_item_id); order_id->order(order_id)
  user_customer_quotation(quotation_id*, customer_id*)  PK(quotation_id,customer_id)  customer_id->customer(customer_id)
```
Differences:
- C Quotation.Creation_Time
- C Quotation.Creator_User_ID
- C Quotation.Deletion_Time
- C Quotation.Description
- C Quotation.Quotation_Number
- C Quotation.Update_Time
- R gold rule not enforced: PK user_customer_quotation(quotation_id)

## 39. 67552f0a13602ec03b41a961

A blog management system manages blog posts and their related comments. Each post has a unique identifier, title, summary, author, body content, and creation time.
Users can create, edit, and delete posts, with user information including User ID, name, and email address.
The comment feature allows users to post comments below articles, with comment information including User ID, comment content, and creation time.   
Record user activities on posts, including the type of operation (create, edit, and delete posts) and timestamp.

Gold schema:
```
  User(Email_Address, Name, User_ID*)  PK(User_ID)
  Article(Article_ID*, Author_ID, Body_Content, Creation_Time, Summary, Title)  PK(Article_ID)  Author_ID->User(User_ID)
  Comment(Article_ID*, Comment_Content, Creation_Time*, User_ID*)  PK(User_ID,Article_ID,Creation_Time)  Article_ID->Article(Article_ID); User_ID->User(User_ID)
  Operation_Record(Article_ID*, Operation_Type, Timestamp*)  PK(Article_ID,Timestamp)  Article_ID->Article(Article_ID)
  User_Manage_Article(Article_ID*, User_ID*)  PK(User_ID,Article_ID)  Article_ID->Article(Article_ID); User_ID->User(User_ID)
```
Generated schema:
```
  users(user_id*, name, email)  PK(user_id)
  posts(post_id*, title, summary, author, body_content, creation_time)  PK(post_id)
  comments(user_id*, post_id*, comment_content, creation_time*)  PK(user_id,post_id,creation_time)  user_id->users(user_id); post_id->posts(post_id)
  user_activities(user_id*, post_id*, operation_type, timestamp*)  PK(user_id,post_id,timestamp)  user_id->users(user_id); post_id->posts(post_id)
```
Differences:
- T User_Manage_Article(Article_ID, User_ID)
- R gold rule not enforced: PK user_activities(post_id,timestamp)
- R gold rule not enforced: FK posts(author) -> users(user_id)

## 40. 67552f0a13602ec03b41a987

In an e-commerce system,
users can browse products and add them to the shopping cart, select the product quantity and apply discounts. When generating an order, the shipping address and payment method need to be specified.
The system includes product information management. Each product has a unique Product ID, Product Name, Original Price, and Discounted Price.       
Order information includes Order Number, User ID, Shipping Address, Amount Paid, Order Time, Payment Time, and Order Status.
The shopping cart records User ID, Product ID, Product Quantity, Discount Amount, and Total Amount.
Please design the database for this e-commerce system based on the above description.

Gold schema:
```
  User(Email, Password, Registration_Time, User_ID*, Username)  PK(User_ID)
  Product(Discounted_Price, Original_Price, Product_ID*, Product_Name)  PK(Product_ID)
  Order(Amount_Paid, Order_Number*, Order_Status, Order_Time, Payment_Time, Shipping_Address, User_ID)  PK(Order_Number)  User_ID->User(User_ID)
  Shopping_Cart(Discount_Amount, Product_ID*, Product_Quantity, Total_Amount, User_ID*)  PK(User_ID,Product_ID)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
```
Generated schema:
```
  Product(product_id*, product_name, original_price, discounted_price)  PK(product_id)
  Order(order_number*, user_id, shipping_address, amount_paid, order_time, payment_time, order_status)  PK(order_number)  user_id->Product(product_id)
  Shopping_Cart(user_id*, product_id*, product_quantity, discount_amount, total_amount)  PK(user_id,product_id)  user_id->Product(product_id); product_id->Product(product_id)
```
Differences:
- T User(Email, Password, Registration_Time, User_ID, Username)
- R rule gold forbids: FK Order(user_id) -> Product(product_id)
- R rule gold forbids: FK Shopping_Cart(user_id) -> Product(product_id)
