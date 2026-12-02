# T102 pack, part 2: is the generated schema correct for the requirements?

The labels and the notation are those of part 1 (results/summaries/t101_judge_pack.md). Fill the lines of these items in data/audit/t101_labels.jsonl.

## 41. 67552f0a13602ec03b41a88c

The requirements analysis for the company's internal management system is as follows:  

Company Management:  
Store company information, including Company ID, Creation Date, Update Date, Company Website, and Company Name. The Company Name is unique. Operations include adding, modifying, and deleting company information, such as the company name and website.  

User Management:  
Store user information, including User ID, Creation Date, Update Date, Is Admin, Real Name, Password Type, Password Salt, Username, Email, Password, Display Name Usage, Is Developer, and Last Login Time. The Username and Email are unique. Operations include registering new users, modifying user information, setting admin and developer roles, and recording the last login time. A company can have multiple users.  

API Key Management:  
Store API key information, including Key ID, Creation Date, Update Date, Private Key, Application Reason, Key Name, and URI. The Key Name is unique and is associated with the user table. A user can only have one API key. Users can apply for an API key and provide a reason for the application.  

Employee Management:  
Store employee information, including Employee ID, Creation Date, Update Date, Employee Name, Position, and Salary. This is associated with the company table, and a company can have multiple employees. Operations include managing employee information such as name, position, and salary, as well as assigning employees to different companies.  

Site Management:  
Store site information, including Site ID, Creation Date, Update Date, Database Name, Is Deprecated, Site Name, Hostname, and Site Abbreviation. The Database Name and Site Abbreviation are unique and are associated with the user table. A user can only use one site. Operations include managing site information such as site name, hostname, and site abbreviation, as well as marking sites as deprecated.  

Device Management:  
Store device information, including Device ID, Creation Date, Update Date, Device Name, and Associated Employee ID. This is associated with the employee table, and an employee can manage multiple devices.

Gold schema:
```
  Companies_Table(Company_ID*, Company_Name, Company_Website, Creation_Date, Update_Date)  PK(Company_ID)
  API_Keys_Table(Application_Reason, Creation_Date, Key_ID*, Key_Name, Private_Key, URI, Update_Date)  PK(Key_ID)
  Employees_Table(Company_ID, Creation_Date, Employee_ID*, Employee_Name, Position, Salary, Update_Date)  PK(Employee_ID)
  Sites_Table(Creation_Date, Database_Name, Hostname, Is_Deprecated, Site_Abbreviation, Site_ID*, Site_Name, Update_Date)  PK(Site_ID)
  Devices_Table(Associated_Employee_ID, Creation_Date, Device_ID*, Device_Name, Update_Date)  PK(Device_ID)
  Users_Table(Company_ID, Creation_Date, Display_Name_Usage, Email, Is_Admin, Is_Developer, Last_Login_Time, Password, Password_Salt, Password_Type, Real_Name, Site_ID, Update_Date, User_ID*, Username)  PK(User_ID)  Site_ID->Sites_Table(Site_ID)
```
Generated schema:
```
  Company(company_id*, creation_date, update_date, company_website, company_name)  PK(company_id); UQ(company_name)
  User(user_id*, creation_date, update_date, is_admin, real_name, password_type, password_salt, username, email, password, display_name_usage, is_developer, last_login_time, company_id)  PK(user_id); UQ(username); UQ(email)  company_id->Company(company_id)
  ApiKey(key_id*, creation_date, update_date, private_key, application_reason, key_name, uri, user_id)  PK(key_id); UQ(key_name); UQ(user_id)  user_id->User(user_id)
  Employee(employee_id*, creation_date, update_date, employee_name, position, salary, company_id)  PK(employee_id)  company_id->Company(company_id)
  Site(site_id*, creation_date, update_date, database_name, is_deprecated, site_name, hostname, site_abbreviation, user_id)  PK(site_id); UQ(database_name); UQ(site_abbreviation); UQ(user_id)  user_id->User(user_id)
  Device(device_id*, creation_date, update_date, device_name, associated_employee_id)  PK(device_id)  associated_employee_id->Employee(employee_id)
```
Differences:
- C Users_Table.Site_ID
- R rule gold forbids: UQ Company(company_name)
- R rule gold forbids: UQ User(username)
- R rule gold forbids: UQ User(email)
- R rule gold forbids: UQ ApiKey(key_name)
- R rule gold forbids: UQ Site(database_name)
- R rule gold forbids: UQ Site(site_abbreviation)
- R rule gold forbids: FK User(company_id) -> Company(company_id)
- R rule gold forbids: FK Employee(company_id) -> Company(company_id)
- R rule gold forbids: FK Device(associated_employee_id) -> Employee(employee_id)

## 42. 67552f0a13602ec03b41a967

This database is a house rental management system that can achieve the following main functions:

1: Management of district and street information: You can add, delete, and modify district and street information to ensure that the geographical classification of house rental information is accurate.

2: House type management: Define different house types, such as single room, whole rental, etc., so that users can choose the right house according to their needs.

3: House information management: Record the detailed information of each house, including the street, type, description and price, etc., so that users can find and understand the details of the house.

4: User management: Manage the user's registration information, including username, password and email, to ensure the information security and privacy of each user.

5: Rental management: Record the user's rental behavior, including the rented house, price, description and rental date, to facilitate tracking of rental status and follow-up services.

6: Query function: Support users to query house information according to conditions such as district, street, house type, etc., and view rental records.

7: Rental record statistics: You can count the rental status of each area, street or house type to provide decision support for managers.

Gold schema:
```
  User(Email, Password, User_ID*, Username)  PK(User_ID)
  Area(Area_ID*, Area_Name)  PK(Area_ID)
  House_Type(Type_ID*, Type_Name)  PK(Type_ID)
  Street(Belongs_to_Area_ID, Street_ID*, Street_Name)  PK(Street_ID)  Belongs_to_Area_ID->Area(Area_ID)
  House(Belongs_to_Street_ID, Description, House_ID*, Price, Type_ID)  PK(House_ID)  Belongs_to_Street_ID->Street(Street_ID); Type_ID->House_Type(Type_ID)
  Lease(Description, House_ID*, Lease_Date*, Price, User_ID*)  PK(User_ID,House_ID,Lease_Date)  House_ID->House(House_ID); User_ID->User(User_ID)
```
Generated schema:
```
  district(district_id*, district_name)  PK(district_id)
  street(street_id*, street_name, district_id)  PK(street_id)  district_id->district(district_id)
  house_type(type_id*, type_name)  PK(type_id)
  house(house_id*, street_id, type_id, description, price)  PK(house_id)  street_id->street(street_id); type_id->house_type(type_id)
  user(user_id*, username, password, email)  PK(user_id)
  rental(rental_id*, user_id, house_id, rental_price, rental_description, rental_date)  PK(rental_id)  user_id->user(user_id); house_id->house(house_id)
```
Differences:
- R gold rule not enforced: PK rental(user_id,house_id,rental_date)

## 43. 67552f0a13602ec03b41a949

The database is a content management system (CMS), specifically designed to support content workflows, such as the DotNetNuke (DNN) platform. The main functions of the system include recording content review and publication processes, maintaining detailed logs of each operation during content creation, review, and publication, such as operation type, operation time, operating user, and related comments. By recording state changes in the workflow, the system enables content version management and tracking. Additionally, the operation audit function provides detailed logging, facilitating administrator auditing and tracking of content change history. The system also supports user permission management, controlling the permissions of different users in the content workflow by recording operating users, ensuring compliance in content management. The workflow management function allows configuration and management of multiple workflow types, supporting different content item workflow states and types. Finally, through the content state monitoring function, administrators can effectively monitor the current and historical states of content, ensuring content quality and compliance.


Gold schema:
```
  Content(Content_Description, Content_ID*, Content_Type, Creation_Time, Title, Update_Time)  PK(Content_ID)
  User(Email, Role, User_ID*, Username)  PK(User_ID)
  Operation_Log(Content_ID, Log_ID*, Operation_Comment, Operation_Time, Operation_Type, Operation_User)  PK(Log_ID)  Content_ID->Content(Content_ID)
  User_Content_Modification(Content_ID*, Modification_Time*, Modified_Content, User_ID*)  PK(User_ID,Content_ID,Modification_Time)  Content_ID->Content(Content_ID); User_ID->User(User_ID)
```
Generated schema:
```
  workflow_type(workflow_type_id*, workflow_name, description)  PK(workflow_type_id)
  content_item(content_id*, title, current_state, workflow_type_id, created_at)  PK(content_id)  workflow_type_id->workflow_type(workflow_type_id)
  workflow_state(state_id*, workflow_type_id, state_name, is_final)  PK(state_id); UQ(workflow_type_id,state_name)  workflow_type_id->workflow_type(workflow_type_id)
  user(user_id*, username, role)  PK(user_id)
  workflow_log(log_id*, content_id, operation_type, operation_time, operating_user_id, previous_state, new_state, comment)  PK(log_id)  content_id->content_item(content_id); operating_user_id->user(user_id)
  permission(permission_id*, user_id, workflow_type_id, can_edit, can_approve, can_publish)  PK(permission_id); UQ(user_id,workflow_type_id)  user_id->user(user_id); workflow_type_id->workflow_type(workflow_type_id)
```
Differences:
- T User_Content_Modification(Content_ID, Modification_Time, Modified_Content, User_ID)
- C Content.Content_Description
- C Content.Update_Time
- C User.Email
- R rule gold forbids: FK workflow_log(operating_user_id) -> user(user_id)

## 44. 67552f0a13602ec03b41a8cc

The customer management and order processing system aims to effectively record and manage customer personal information, order details, payment information, and logistics status. Through this system, businesses can better understand customer needs, enhance customer experience, and optimize order processing efficiency.

The system not only helps businesses track each customer's historical orders, payment status, and logistics status but also provides a record of interactions between customers and the business. It offers important data support for marketing, sales, and customer service teams, helping businesses better perform customer analysis, product recommendations, and customer relationship maintenance.

Customer management:

Manage basic customer information, including name, contact information, address, etc.
Store customer registration information, consumption habits, etc., to provide data support for subsequent marketing and customer service.

Order management:

Record each customer's order information, including order number, order creation time, order status, order total amount, etc.
Track the specific product details of each order (including product ID, quantity, price, etc.).

Payment management:

Record payment information for orders, including payment method, payment time, payment status, etc.
Handle different payment methods (such as credit card, Alipay, WeChat Pay, etc.).

Gold schema:
```
  Customer_Information(Address, Customer_ID*, Gender, Name, Phone)  PK(Customer_ID)  Customer_ID->Customer_Information(Customer_ID)
  Order(Customer_ID, Order_Content, Order_Creation_Time, Order_ID*)  PK(Order_ID)  Customer_ID->Customer_Information(Customer_ID); Order_ID->Order(Order_ID)
  Customer_Payment_Order(Customer_ID*, Order_ID*, Payment_Amount, Payment_Method, Payment_Status, Payment_Time*)  PK(Customer_ID,Order_ID,Payment_Time)  Customer_ID->Customer_Information(Customer_ID); Order_ID->Order(Order_ID)
```
Generated schema:
```
  Customer(customer_id*, name, contact_info, address, registration_date, consumption_habits)  PK(customer_id)
  Order(order_number*, customer_id, creation_time, status, total_amount)  PK(order_number)  customer_id->Customer(customer_id)
  OrderItem(order_number*, product_id*, quantity, price)  PK(order_number,product_id)  order_number->Order(order_number)
  Payment(order_number*, payment_method, payment_time, payment_status)  PK(order_number)  order_number->Order(order_number)
```
Differences:
- C Customer_Information.Gender
- C Order.Order_Content
- C Customer_Payment_Order.Customer_ID
- C Customer_Payment_Order.Payment_Amount
- R rule gold forbids: PK Payment(order_number)

## 45. 67552f0a13602ec03b41a812

The theater management system needs to manage information about performances, actors, and venues, and record the participation of actors in each performance. Specifically:
For each performance, the system shall record the name, start time, end time, and venue.
The theater has multiple venues, each with a name, address, and seating capacity.
The theater also has multiple actors, each with a name, email address, and phone number.
Each performance will invite some actors to participate.

Gold schema:
```
  Venue(Address, Name, Seating_Capacity, Venue_ID*)  PK(Venue_ID)
  Actor(Actor_ID*, Email, Name, Phone_Number)  PK(Actor_ID)
  Performance(End_Time, Name, Performance_ID*, Start_Time, Venue_ID)  PK(Performance_ID)  Venue_ID->Venue(Venue_ID)
  Actor_Participation_in_Performance(Actor_ID*, Performance_ID*)  PK(Performance_ID,Actor_ID)  Actor_ID->Actor(Actor_ID); Performance_ID->Performance(Performance_ID)
```
Generated schema:
```
  venue(venue_name*, address, seating_capacity)  PK(venue_name)
  actor(actor_name*, email, phone_number)  PK(actor_name)
  performance(performance_name*, start_time*, end_time, venue_name)  PK(performance_name,start_time)  venue_name->venue(venue_name)
  performance_actor(performance_name*, actor_name*)  PK(performance_name,actor_name)  actor_name->actor(actor_name)
```
Differences:
- C Venue.Venue_ID
- C Actor.Actor_ID
- C Performance.Performance_ID
- R rule gold forbids: PK venue(venue_name)
- R rule gold forbids: PK actor(actor_name)
- R rule gold forbids: PK performance(performance_name,start_time)
- R rule gold forbids: FK performance(venue_name) -> venue(venue_name)
- R rule gold forbids: FK performance_actor(actor_name) -> actor(actor_name)

## 46. 67552f0a13602ec03b41a9bd

Business Requirement Description:
The following describes a Library Management System. The system’s main features might include:
1.Student Management: Includes adding, modifying, deleting, and querying student information. Each student has a Student ID, Name, Student Number, Grade, Major, Contact Number, and Email.
2.Administrator Management: Includes adding, modifying, deleting, and querying administrator information. The administrator details include Administrator ID, Name, Job Number, Contact Number, Email, and Position.
3.Book Management: Includes adding, modifying, deleting, and querying book information. Book details include Book ID, Title, Author, Publisher, Publication Date, Category, Stock Quantity, and Borrowed Quantity.
4.Book Borrowing Management: Includes adding, modifying, deleting, and querying student borrowing records. The records include Student ID, Borrowed Book ID, Borrow Date, Return Date, and Review Status.
5.Book Returning Management: Includes adding, modifying, deleting, and querying student returning records. The records include Student ID, Borrowed Book ID, Return Date, and Review Status.
6.Audit Management: Administrators review book borrowing and returning actions. The audit includes Administrator ID, Book ID, Borrowing Status, Audit Date, and Audit Result.

Gold schema:
```
  Student(Contact_Number, Email, Grade, Major, Name, Student_ID*, Student_Number)  PK(Student_ID)
  Administrator(Administrator_ID*, Contact_Number, Email, Job_Number, Name, Position)  PK(Administrator_ID)
  Book(Author, Book_ID*, Borrowed_Quantity, Category, Publication_Date, Publisher, Stock_Quantity, Title)  PK(Book_ID)
  Student_Borrow_Book(Borrow_Date, Borrowed_Book_ID*, Return_Date, Review_Status, Student_ID*)  PK(Student_ID,Borrowed_Book_ID)  Borrowed_Book_ID->Book(Book_ID); Student_ID->Student(Student_ID)
  Student_Return_Book(Book_ID, Return_Date, Returned_Book_ID*, Review_Status, Student_ID*)  PK(Student_ID,Returned_Book_ID)  Returned_Book_ID->Book(Book_ID); Student_ID->Student(Student_ID)
  Administrator_Audit(Administrator_ID*, Audit_Date, Audit_Result, Book_ID*, Borrowing_Status)  PK(Administrator_ID,Book_ID)  Administrator_ID->Administrator(Administrator_ID); Book_ID->Book(Book_ID)
```
Generated schema:
```
  Student(student_id*, name, student_number, grade, major, contact_number, email)  PK(student_id)
  Administrator(administrator_id*, name, job_number, contact_number, email, position)  PK(administrator_id)
  Book(book_id*, title, author, publisher, publication_date, category, stock_quantity, borrowed_quantity)  PK(book_id)
  BorrowingRecord(student_id*, book_id*, borrow_date*, return_date, review_status)  PK(student_id,book_id,borrow_date)  student_id->Student(student_id); book_id->Book(book_id)
  ReturningRecord(student_id*, book_id*, return_date*, review_status)  PK(student_id,book_id,return_date)  student_id->Student(student_id); book_id->Book(book_id)
  Audit(administrator_id*, book_id*, borrowing_status, audit_date*, audit_result)  PK(administrator_id,book_id,audit_date)  administrator_id->Administrator(administrator_id); book_id->Book(book_id)
```
Differences:
- C Student_Return_Book.Returned_Book_ID
- R gold rule not enforced: PK BorrowingRecord(student_id,book_id)
- R gold rule not enforced: PK Audit(administrator_id,book_id)
- R rule gold forbids: PK BorrowingRecord(student_id,book_id,borrow_date)
- R rule gold forbids: PK ReturningRecord(student_id,book_id,return_date)
- R rule gold forbids: PK Audit(administrator_id,book_id,audit_date)
- R rule gold forbids: FK ReturningRecord(book_id) -> Book(book_id)

## 47. 67552f0b13602ec03b41aa60

the database is a material terminal distribution management system, with its primary functions being the efficient management of material storage, dispatch, inventory management, and transportation processes. the system can record basic information of materials, inventory status, warehouse information, transportation vehicles, and driver situations, while also tracking the history of material transportation and storage to ensure controllable material circulation. below is the database table design and business requirements description of the system:


function: used to record the basic information of all materials. material id is the unique identifier. each material includes information such as name, type, specification, weight, volume, and source location for management and tracking purposes.


function: used to record information about the warehouses where materials are stored. includes warehouse id, name, address, type (e.g., storage, sorting), maximum capacity, current inventory level, and remaining capacity, helping manage the storage capacity and usage of warehouses.


function: records information about all vehicles used for transporting materials, including vehicle type (e.g., truck, trailer), license plate number, maximum load, current load, and assigned driver id. this table helps manage transportation tools and their status.


function: records information about all drivers, including name, gender, phone number, driving license number, and age.

function: used to record the storage status of materials, including material id, the warehouse they are in, storage time, storage quantity, and notes, helping trace the storage history of materials and the increase in current inventory.


function: records the dispatch status of materials, including material id, dispatch time, dispatch quantity, the warehouse they are in, and notes, used to track the outflow process of materials and ensure the accuracy of material inventory.


function: records information for each material transportation task, including the materials transported, the vehicle used, transportation start time, destination, and driver id. this table is used to manage the transportation process of materials, ensuring materials arrive at their destination on time.

Gold schema:
```
  Material(Material_ID*, Name, Source_Location, Specification, Type, Volume, Weight)  PK(Material_ID)
  Warehouse(Address, Current_Inventory_Level, Maximum_Capacity, Name, Remaining_Capacity, Type, Warehouse_ID*)  PK(Warehouse_ID)
  Driver(Age, Driver_ID*, Driving_License_Number, Gender, Name, Phone_Number)  PK(Driver_ID)
  Material_Storage(Material_ID*, Notes, Storage_Quantity, Storage_Time*, Warehouse_ID*)  PK(Material_ID,Warehouse_ID,Storage_Time)  Material_ID->Material(Material_ID); Warehouse_ID->Warehouse(Warehouse_ID)
  Material_Dispatch(Dispatch_Quantity, Dispatch_Time*, Material_ID*, Notes, Warehouse_ID*)  PK(Material_ID,Warehouse_ID,Dispatch_Time)  Material_ID->Material(Material_ID); Warehouse_ID->Warehouse(Warehouse_ID)
  Vehicle(Assigned_Driver_ID, Current_Load, License_Plate_Number, Maximum_Load, Vehicle_ID*, Vehicle_Type)  PK(Vehicle_ID)  Assigned_Driver_ID->Driver(Driver_ID)
  Material_Transportation(Destination, Driver_ID, Material_ID*, Transportation_Start_Time*, Vehicle_ID*)  PK(Vehicle_ID,Material_ID,Transportation_Start_Time)  Driver_ID->Driver(Driver_ID); Material_ID->Material(Material_ID); Vehicle_ID->Vehicle(Vehicle_ID)
```
Generated schema:
```
  material(material_id*, name, type, specification, weight, volume, source_location)  PK(material_id)
  warehouse(warehouse_id*, name, address, type, maximum_capacity, current_inventory_level, remaining_capacity)  PK(warehouse_id)
  vehicle(vehicle_id*, type, license_plate_number, maximum_load, current_load, assigned_driver_id)  PK(vehicle_id)  assigned_driver_id->driver(driver_id)
  driver(driver_id*, name, gender, phone_number, driving_license_number, age)  PK(driver_id)
  storage_record(material_id*, warehouse_id*, storage_time*, storage_quantity, notes)  PK(material_id,warehouse_id,storage_time)  material_id->material(material_id); warehouse_id->warehouse(warehouse_id)
  dispatch_record(material_id*, dispatch_time*, dispatch_quantity, warehouse_id, notes)  PK(material_id,dispatch_time)  material_id->material(material_id); warehouse_id->warehouse(warehouse_id)
  transport_task(material_id*, vehicle_id*, transportation_start_time*, destination, driver_id)  PK(material_id,vehicle_id,transportation_start_time)  material_id->material(material_id); vehicle_id->vehicle(vehicle_id); driver_id->driver(driver_id)
```
Differences:
- R rule gold forbids: PK dispatch_record(material_id,dispatch_time)

## 48. 67552f0a13602ec03b41a9b4

A dormitory management system is used to manage dormitories, users, and related information summaries. The functional requirements are as follows:
Dormitory information management stores relevant information about dormitories, including the unique dormitory ID, dormitory number, number of dormitory members, affiliated college, and dormitory type.
User information management stores personal information of users, including the unique user ID, name, gender, age, contact information, and personal profile.
Dormitory member management uses Foreign key to link the dormitory information table and the user information table, thereby recording the user information contained in each dormitory.
Information summary management uses Foreign key to link the dormitory information table and the user information table, and stores the summarized data of dormitory and user information.

Gold schema:
```
  Dormitory(Affiliated_College, Dormitory_ID*, Dormitory_Number, Dormitory_Type, Number_of_Dormitory_Members)  PK(Dormitory_ID)
  Information_Summary(Dormitory_ID, Summary_Information, User_ID*)  PK(User_ID)
  User(Age, Contact_Information, Dormitory_ID, Gender, Name, Personal_Profile, User_ID*)  PK(User_ID)  Dormitory_ID->Dormitory(Dormitory_ID)
```
Generated schema:
```
  dormitory(dormitory_id*, dormitory_number, member_count, affiliated_college, dormitory_type)  PK(dormitory_id)
  user(user_id*, name, gender, age, contact_info, profile)  PK(user_id)
  dormitory_member(dormitory_id*, user_id*)  PK(dormitory_id,user_id)  dormitory_id->dormitory(dormitory_id); user_id->user(user_id)
  information_summary(dormitory_id*, user_id*, summary_data)  PK(dormitory_id,user_id)  dormitory_id->dormitory(dormitory_id); user_id->user(user_id)
```
Differences:
- C Dormitory.Number_of_Dormitory_Members
- C User.Dormitory_ID
- R gold rule not enforced: PK information_summary(user_id)
- R rule gold forbids: PK information_summary(dormitory_id,user_id)
- R rule gold forbids: FK information_summary(dormitory_id) -> dormitory(dormitory_id)
- R rule gold forbids: FK information_summary(user_id) -> user(user_id)

## 49. 67552f0b13602ec03b41aafc

This is a voter information management system. For voter management, the system records basic information of each voter, including unique voter ID, name, residential address, and registration status. Each eligible voter must register their voting district through the system and can only register in one district. For address management, the system records basic information of each address, including unique address ID, detailed address, and type (city or town). For district management, the system records basic information of each district, including unique district ID, name, and type. A voter's district is determined by their residential address, and each person can only have one address. A district may contain multiple towns, while larger cities may contain multiple districts.

Gold schema:
```
  Address(Address_ID*, Detailed_address, Type)  PK(Address_ID)
  City(City_ID*, Name, Region)  PK(City_ID)
  District(City_ID, District_ID*, Name, Type)  PK(District_ID)  City_ID->City(City_ID)
  Voter(Address_ID, Name, Registration_district_ID, Registration_status, Voter_ID*)  PK(Voter_ID)  Address_ID->Address(Address_ID); Registration_district_ID->District(District_ID)
  Town(District_ID, Name, Region, Town_ID*)  PK(Town_ID)  District_ID->District(District_ID)
```
Generated schema:
```
  voter(voter_id*, name, residential_address_id, registration_status, district_id)  PK(voter_id)  residential_address_id->address(address_id); district_id->district(district_id)
  address(address_id*, detailed_address, type)  PK(address_id)
  district(district_id*, name, type)  PK(district_id)
```
Differences:
- T City(City_ID, Name, Region)
- T Town(District_ID, Name, Region, Town_ID)
- C District.City_ID

## 50. 67552f0b13602ec03b41aa44

Shopping Cart System Requirements: Based on the example of JD.com’s shopping cart, the system needs to implement the following functions:
1.User Functions: Users can log in via multiple methods. Each user has a unique user ID, username, password, contact information, and registration time.
2.Product Management: Each product includes a product ID, product name, price, stock quantity, and product description.
3.Order Management: Each order includes an order ID, user ID, product ID, quantity, total price, order time, and order status.
4.Purchase Management: Each user can add multiple products to the shopping cart and place multiple orders. Each order can contain multiple products.

Gold schema:
```
  User(Contact_Information, Password, Registration_Time, User_ID*, Username)  PK(User_ID)
  Product(Price, Product_Description, Product_ID*, Product_Name, Stock_Quantity)  PK(Product_ID)
  Add_to_Cart(Is_Selected, Product_ID*, Quantity, User_ID*)  PK(User_ID,Product_ID)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  Order(Order_ID*, Order_Status, Order_Time, Product_ID, Quantity, Total_Price, User_ID)  PK(Order_ID)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_and_Order(Order_ID*, Order_Status, Order_Time, Product_ID, Quantity, Total_Price, User_ID*)  PK(Order_ID,User_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID); User_ID->User(User_ID)
  Order_and_Product(Order_ID*, Order_Status, Order_Time, Product_ID*, Quantity, Total_Price, User_ID)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID); User_ID->User(User_ID)
```
Generated schema:
```
  User(user_id*, username, password, contact_info, registration_time)  PK(user_id)
  Product(product_id*, product_name, price, stock_quantity, product_description)  PK(product_id)
  Order(order_id*, user_id, product_id, quantity, total_price, order_time, order_status)  PK(order_id)  user_id->User(user_id); product_id->Product(product_id)
```
Differences:
- T Add_to_Cart(Is_Selected, Product_ID, Quantity, User_ID)
- T User_and_Order(Order_ID, Order_Status, Order_Time, Product_ID, Quantity, Total_Price, User_ID)
- T Order_and_Product(Order_ID, Order_Status, Order_Time, Product_ID, Quantity, Total_Price, User_ID)

## 51. 67552f0a13602ec03b41a87f

Business Requirements Description:
This database is for an Agile Development Management System used to manage stories (requirements), tasks, sprints (iterations), and acceptance criteria within a project. The primary features include:
1.Manage Stories (Requirements): Create and edit stories, including story descriptions, status, story points, and titles. Assign stories to specific projects and sprints.
2.Manage Tasks: For each story, create and assign tasks, including task titles, descriptions, and status.
3.Manage Sprints (Iterations): Create and manage sprints within a project. Each sprint belongs to a project and includes a name, start time, end time, and status. Assign stories to specific sprints.
4.Manage Acceptance Criteria: For each story, create acceptance criteria, including criteria ID, description, and status. Track and manage the acceptance criteria for stories.
5.Message Event Management: Record message events related to specific topics, including event ID, subject, message reference, version, creation time, and update time. This is used for messaging and event recording within the project.
Through these features, the system helps teams better manage and track project progress, ensuring each story and task is completed on time and meets the acceptance criteria.

Gold schema:
```
  Project(creation_time, project_ID*, project_description, project_name, update_time)  PK(project_ID)
  Acceptance_Criteria_Table(acceptance_criteria_ID*, description, status)  PK(acceptance_criteria_ID)
  Sprint(end_time, project_ID, sprint_ID*, sprint_name, start_time, status)  PK(sprint_ID)  project_ID->Project(project_ID)
  Message_Event(creation_time, message_event_ID*, message_reference, project_ID, subject, update_time, version)  PK(message_event_ID)  project_ID->Project(project_ID)
  Story(description, project_ID, sprint_ID, status, story_ID*, story_points, title)  PK(story_ID)  project_ID->Project(project_ID); sprint_ID->Sprint(sprint_ID)
  Task(description, status, story_ID, task_ID*, title)  PK(task_ID)  story_ID->Story(story_ID)
```
Generated schema:
```
  project(project_id*, name)  PK(project_id)
  sprint(sprint_id*, project_id, name, start_time, end_time, status)  PK(sprint_id)  project_id->project(project_id)
  story(story_id*, project_id, sprint_id, title, description, status, story_points)  PK(story_id)  project_id->project(project_id); sprint_id->sprint(sprint_id)
  task(task_id*, story_id, title, description, status)  PK(task_id)  story_id->story(story_id)
  acceptance_criteria(criteria_id*, story_id, description, status)  PK(criteria_id)  story_id->story(story_id)
  message_event(event_id*, topic, subject, message_reference, version, creation_time, update_time)  PK(event_id)
```
Differences:
- C Project.creation_time
- C Project.project_description
- C Project.update_time
- C Message_Event.project_ID

## 52. 67552f0a13602ec03b41aa02

This is an online food ordering system. For dish management, the system supports maintaining basic dish information (dish ID, dish name, price, etc.), records detailed dish information (ingredients, taste, recommendation index, etc.), and manages dish classification information (cuisine type, special features, recommendation status, etc.). For user management, the system maintains basic user information (user ID, username, password, etc.), records detailed user information (name, phone, address, etc.), and manages user account information (registration time, account status, etc.). For order management, the system records order information (order ID, order time, order status, etc.), maintains order details (dish ID, dish quantity, unit price, total amount, etc.), and manages delivery information (delivery address, delivery time, delivery person, etc.). For shopping cart management, the system records shopping cart information (user ID, dish ID, quantity, etc.), and maintains shopping cart status (add time, settlement status, etc.).


Gold schema:
```
  Dish(Cuisine_type, Dish_ID*, Dish_name, Ingredients, Price, Recommendation_index, Recommended, Special_features, Taste)  PK(Dish_ID)
  User(Account_status, Address, Name, Password, Phone, Registration_time, User_ID*, Username)  PK(User_ID)
  Order(Delivery_address, Delivery_person, Delivery_time, Order_ID*, Order_status, Order_time)  PK(Order_ID)
  Shopping_cart(Add_time*, Dish_ID*, Quantity, Settlement_status, User_ID*)  PK(Dish_ID,User_ID,Add_time)  Dish_ID->Dish(Dish_ID); User_ID->User(User_ID)
  Order_detail(Dish_ID*, Dish_quantity, Order_ID*, Total_amount, Unit_price)  PK(Dish_ID,Order_ID)  Dish_ID->Dish(Dish_ID); Order_ID->Order(Order_ID)
```
Generated schema:
```
  dish(dish_id*, dish_name, price)  PK(dish_id)
  dish_detail(dish_id*, ingredients, taste, recommendation_index)  PK(dish_id)  dish_id->dish(dish_id)
  dish_classification(dish_id*, cuisine_type, special_features, recommendation_status)  PK(dish_id)  dish_id->dish(dish_id)
  user(user_id*, username, password)  PK(user_id)
  user_detail(user_id*, name, phone, address)  PK(user_id)  user_id->user(user_id)
  user_account(user_id*, registration_time, account_status)  PK(user_id)  user_id->user(user_id)
  order(order_id*, order_time, order_status)  PK(order_id)
  order_detail(order_id*, dish_id*, quantity, unit_price, total_amount)  PK(order_id,dish_id)  order_id->order(order_id); dish_id->dish(dish_id)
  delivery(order_id*, delivery_address, delivery_time, delivery_person)  PK(order_id)  order_id->order(order_id)
  shopping_cart(user_id*, dish_id*, quantity, add_time, settlement_status)  PK(user_id,dish_id)  user_id->user(user_id); dish_id->dish(dish_id)
```
Differences:
- C Dish.Cuisine_type
- C Dish.Ingredients
- C Dish.Recommendation_index
- C Dish.Recommended
- C Dish.Special_features
- C Dish.Taste
- C User.Account_status
- C User.Address
- C User.Name
- C User.Phone
- C User.Registration_time
- C Order.Delivery_address
- C Order.Delivery_person
- C Order.Delivery_time
- R rule gold forbids: PK shopping_cart(user_id,dish_id)

## 53. 67552f0a13602ec03b41a800

The manuscript management process for a news organization is as follows: The organization employs multiple reporters, with reporter information including Reporter ID, name, email, and phone number. Reporters write news manuscripts, with manuscript information including Manuscript ID, title, content, submission time, review time, publication time, and status. Each manuscript is written by multiple reporters and is reviewed by multiple editors, with editor information including Editor ID, name, email, and phone number. Once approved, the manuscript is handed over to multiple publishers responsible for different sections, with publisher information including Publisher ID, name, email, and phone number. Each manuscript undergoes two stages after submission: review and publication, with review and publication times recorded separately. Manuscript status includes pending review, reviewed, and published.

Gold schema:
```
  Reporter(Email, Name, Phone, Reporter_ID*)  PK(Reporter_ID)
  Editor(Editor_ID*, Email, Name, Phone)  PK(Editor_ID)
  Publisher(Email, Name, Phone, Publisher_ID*, Responsible_Section)  PK(Publisher_ID)
  Manuscript(Content, Manuscript_ID*, Status, Title)  PK(Manuscript_ID)
  Writing_Record(Manuscript_ID*, Manuscript_Submission_Time*, Reporter_ID*, Responsible_Part*)  PK(Reporter_ID,Manuscript_ID,Manuscript_Submission_Time,Responsible_Part)  Manuscript_ID->Manuscript(Manuscript_ID); Reporter_ID->Reporter(Reporter_ID)
  Review_Record(Editor_ID*, Manuscript_ID*, Manuscript_Review_Time*, Review_Part*)  PK(Editor_ID,Manuscript_ID,Manuscript_Review_Time,Review_Part)  Editor_ID->Editor(Editor_ID); Manuscript_ID->Manuscript(Manuscript_ID)
  Publication_Record(Manuscript_ID*, Publication_Time*, Publisher_ID*)  PK(Publisher_ID,Manuscript_ID,Publication_Time)  Manuscript_ID->Manuscript(Manuscript_ID); Publisher_ID->Publisher(Publisher_ID)
```
Generated schema:
```
  reporter(reporter_id*, name, email, phone_number)  PK(reporter_id)
  editor(editor_id*, name, email, phone_number)  PK(editor_id)
  publisher(publisher_id*, name, email, phone_number)  PK(publisher_id)
  manuscript(manuscript_id*, title, content, submission_time, review_time, publication_time, status)  PK(manuscript_id)
  manuscript_reporter(manuscript_id*, reporter_id*)  PK(manuscript_id,reporter_id)  manuscript_id->manuscript(manuscript_id); reporter_id->reporter(reporter_id)
  manuscript_editor(manuscript_id*, editor_id*)  PK(manuscript_id,editor_id)  manuscript_id->manuscript(manuscript_id); editor_id->editor(editor_id)
  manuscript_publisher(manuscript_id*, publisher_id*)  PK(manuscript_id,publisher_id)  manuscript_id->manuscript(manuscript_id); publisher_id->publisher(publisher_id)
```
Differences:
- C Publisher.Responsible_Section
- C Writing_Record.Manuscript_Submission_Time
- C Writing_Record.Responsible_Part
- C Review_Record.Manuscript_Review_Time
- C Review_Record.Review_Part
- C Publication_Record.Publication_Time
- R gold rule not enforced: FK manuscript_publisher(publisher_id) -> editor(editor_id)
- R gold rule not enforced: FK manuscript_editor(editor_id) -> publisher(publisher_id)
- R rule gold forbids: PK manuscript_reporter(manuscript_id,reporter_id)
- R rule gold forbids: PK manuscript_editor(manuscript_id,editor_id)
- R rule gold forbids: PK manuscript_publisher(manuscript_id,publisher_id)
- R rule gold forbids: FK manuscript_editor(editor_id) -> editor(editor_id)
- R rule gold forbids: FK manuscript_publisher(publisher_id) -> publisher(publisher_id)

## 54. 67552f0a13602ec03b41a9f9

The system includes the following functionalities:
1.Registration and Login Functionality
New User Registration: Teachers and students can register new accounts. The system must verify the uniqueness of student ID or teacher ID.
User Login: After registration, users can log in to the system. The system must authenticate the user’s identity to prevent impersonation.
User Information: Each user has a unique user ID, username, password, student number (or teacher ID), role, registration time, and last login time.
2.Sign-in Functionality
Student Sign-in: Students can sign in online. The system uses IP address and time constraints to prevent impersonation and multiple sign-ins. The system records the current sign-in status.
Teacher Control Sign-in: Teachers can start and stop sign-in through control flags, view sign-in details. The control flag includes flag ID, teacher ID, sign-in start time, and end time.
3.Statistics Functionality
Student Attendance Statistics: The system records each sign-in event and uses the total sign-in count to calculate the student’s regular performance.
4.Class and Course Management
Class Information: Each student’s class includes class name, major, and grade.
Course Information: Each course includes course name and description.
Relationships: Each class has multiple students, and each course is taught by a teacher. 

Gold schema:
```
  User(Last_Login_Time, Password, Registration_Time, Role, Student_ID, User_ID*, Username)  PK(User_ID)
  Class(Class_ID*, Class_Name, Grade, Major)  PK(Class_ID)
  Sign_in(IP_Address, Sign_in_Status, Sign_in_Time*, User_ID*)  PK(User_ID,Sign_in_Time)  User_ID->User(User_ID)
  Course(Course_Description, Course_ID*, Course_Name, Teacher_ID)  PK(Course_ID)  Teacher_ID->User(User_ID)
  Control_Flag(Sign_in_End_Time, Sign_in_Start_Time*, Teacher_ID*)  PK(Teacher_ID,Sign_in_Start_Time)  Teacher_ID->User(User_ID)
  Grade(Course_ID, Final_Grade, Grade_ID*, Regular_Grade, Student_ID, Total_Grade)  PK(Grade_ID)  Course_ID->Course(Course_ID); Student_ID->User(User_ID)
```
Generated schema:
```
  users(user_id*, username, password, student_number, teacher_id, role, registration_time, last_login_time)  PK(user_id)
  sign_in_events(user_id*, sign_in_time*, ip_address, status)  PK(user_id,sign_in_time)  user_id->users(user_id)
  sign_in_control(flag_id*, teacher_id, start_time, end_time)  PK(flag_id)  teacher_id->users(user_id)
  classes(class_name*, major, grade)  PK(class_name)
  courses(course_name*, description)  PK(course_name)
  class_students(class_name*, user_id*)  PK(class_name,user_id)  class_name->classes(class_name); user_id->users(user_id)
  course_teachers(course_name*, teacher_id*)  PK(course_name,teacher_id)  course_name->courses(course_name); teacher_id->users(user_id)
```
Differences:
- T Grade(Course_ID, Final_Grade, Grade_ID, Regular_Grade, Student_ID, Total_Grade)
- C Class.Class_Name
- C Course.Course_ID
- C Course.Teacher_ID
- R gold rule not enforced: PK sign_in_control(teacher_id,start_time)
- R rule gold forbids: PK courses(course_name)

## 55. 67552f0a13602ec03b41a7db

The main function of a contract and project management system is to manage the contracts between the company and the customer and the execution of each project. The system supports the entry and tracking of contracts, the progress and budget control of projects, and can record contract change information. The following is a specific business description:
Contract management: The system can manage various contracts signed between the company and the customer, including basic information of the contract, such as contract name, signing date, amount, status, etc. Each contract is associated with a specific project to ensure that the performance of the contract is synchronized with the progress of the project.
Project management: The system can record and manage the detailed information of multiple projects, including project name, start date, expected completion date, actual completion date, budget and location, etc. The project management function helps monitor the implementation of the project to ensure that the project is carried out as planned and the budget is effectively controlled.
Relationship management between projects and contracts: The system supports the association between each project and multiple contracts. By managing the relationship between projects and contracts, it can ensure that each project has corresponding contract support, and at the same time track the execution of the contract during the project implementation process.
Contract change record: The system can record the change history of each contract, including information such as the change date, change content, and the changed contract amount. Contract change records help track the contract adjustment process and ensure that contract changes can be followed up and managed in a timely manner.
The system is designed to ensure efficient management of contracts and projects, support the tracking of contract changes, and help companies fully understand project progress and contract performance through the association between projects and contracts, thereby improving the transparency and control of project execution.



Gold schema:
```
  Project(Actual_Completion_Date, Budget, Expected_Completion_Date, Location, Project_Name, Project_Number*, Start_Date)  PK(Project_Number)
  Contract(Contract_Amount, Contract_Name, Contract_Number*, Contract_Status, Project_Number, Signing_Date)  PK(Contract_Number)  Project_Number->Project(Project_Number)
  Project_Includes_Contract(Contract_Number*, Project_Number*)  PK(Project_Number,Contract_Number)  Contract_Number->Contract(Contract_Number); Project_Number->Project(Project_Number)
  Contract_Change_Record(Change_Amount, Change_Content, Change_Date, Change_Number*, Contract_Number)  PK(Change_Number)  Contract_Number->Contract(Contract_Number)
```
Generated schema:
```
  customer(customer_id*, customer_name)  PK(customer_id)
  project(project_id*, project_name, start_date, expected_completion_date, actual_completion_date, budget, location)  PK(project_id)
  contract(contract_id*, contract_name, signing_date, amount, status, project_id, customer_id)  PK(contract_id)  project_id->project(project_id); customer_id->customer(customer_id)
  contract_change(contract_id*, change_date*, change_content, changed_amount)  PK(contract_id,change_date)  contract_id->contract(contract_id)
```
Differences:
- C Project_Includes_Contract.Project_Number
- C Contract_Change_Record.Change_Number
- R gold rule not enforced: FK customer(customer_id) -> contract(contract_id)
- R rule gold forbids: PK customer(customer_id)
- R rule gold forbids: PK contract_change(contract_id,change_date)

## 56. 67552f0a13602ec03b41a8ea

Description of Social Network System Requirements: For user registration and login, users can register and log in to the system using username and password. The system supports different types of users, such as regular users and administrators. For personal information management, users can fill in and manage basic personal information, including name, phone, address, email, birthday, gender, relationship status, interests, etc., and can edit detailed information such as personal profile, motto, hometown, and current location. For user connection management, users can establish connections with other users, and the system records the connection time. Users can send and receive connection requests, and the system records the request sending time. For user homepage management, users can create personal homepages, including title, introduction, and creation time. Other users can join user's homepage and the joining time is recorded. For homepage feed management, users can post updates on their own homepage, including text content, and the posting time is recorded. Other users can also post updates on user's homepage, creating interaction. For the functionality of users joining multiple homepages, users can join multiple different homepages, and the joining time is recorded. The system supports associations between users and multiple homepages.


Gold schema:
```
  User(Address, Birthday, Current_location, Email, Gender, Hometown, Interests, Motto, Name, Password, Personal_profile, Phone, Relationship_status, User_ID*, User_type, Username)  PK(User_ID)
  User_homepage(Creation_time, Homepage_ID*, Introduction, Title, User_ID)  PK(Homepage_ID)  User_ID->User(User_ID)
  User_connection_request_record(Receiver_user_ID, Record_ID*, Send_time, Sender_user_ID)  PK(Record_ID)  Receiver_user_ID->User(User_ID); Sender_user_ID->User(User_ID)
  User_connection_establishment_record(Connection_time, Receiver_ID, Record_ID*, Sender_ID)  PK(Record_ID)  Receiver_ID->User(User_ID); Sender_ID->User(User_ID)
  Feed(Feed_ID*, Feed_content, Homepage_ID, Post_time, User_ID)  PK(Feed_ID)  Homepage_ID->User_homepage(Homepage_ID); User_ID->User(User_ID)
  User_homepage_join(Homepage_ID*, Join_time*, User_ID*)  PK(Join_time,Homepage_ID,User_ID)  Homepage_ID->User_homepage(Homepage_ID); User_ID->User(User_ID)
```
Generated schema:
```
  users(username*, password, user_type, name, phone, address, email, birthday, gender, relationship_status, interests, profile, motto, hometown, current_location)  PK(username)
  connections(user_id*, connected_user_id*, connection_time)  PK(user_id,connected_user_id)  user_id->users(username); connected_user_id->users(username)
  connection_requests(sender_id*, receiver_id*, request_time)  PK(sender_id,receiver_id)  sender_id->users(username); receiver_id->users(username)
  homepages(owner_id*, title, introduction, creation_time)  PK(owner_id)  owner_id->users(username)
  homepage_members(user_id*, homepage_id*, joining_time)  PK(user_id,homepage_id)  user_id->users(username); homepage_id->homepages(owner_id)
  posts(user_id*, homepage_id*, content, posting_time*)  PK(user_id,homepage_id,posting_time)  user_id->users(username); homepage_id->homepages(owner_id)
```
Differences:
- C User.User_ID
- C User_homepage.User_ID
- C User_connection_request_record.Sender_user_ID
- C User_connection_establishment_record.Record_ID
- C Feed.Feed_ID
- R gold rule not enforced: PK connections(connected_user_id)
- R rule gold forbids: PK users(username)
- R rule gold forbids: PK connection_requests(sender_id,receiver_id)
- R rule gold forbids: PK homepage_members(user_id,homepage_id)
- R rule gold forbids: PK posts(user_id,homepage_id,posting_time)
- R rule gold forbids: FK connections(user_id) -> users(username)
- R rule gold forbids: FK connections(connected_user_id) -> users(username)
- R rule gold forbids: FK connection_requests(sender_id) -> users(username)
- R rule gold forbids: FK connection_requests(receiver_id) -> users(username)
- R rule gold forbids: FK homepages(owner_id) -> users(username)
- R rule gold forbids: FK homepage_members(user_id) -> users(username)
- R rule gold forbids: FK posts(user_id) -> users(username)

## 57. 67552f0a13602ec03b41a976

The blockchain transaction record and management system is designed to manage and record transaction information on the Tezos blockchain. The system encompasses multiple users, each identified by a User ID, a Username, a Public Key, an Address, and a Creation Time. The system records block information from the blockchain, with each block identified by a Block ID, a Block Hash, a Creation Time, a Block Size, and a Previous Block ID. Transaction information between users is also recorded, with each transaction containing Sender ID, Receiver ID, Transaction Amount, Transaction Time, Block ID, Operation Type, and Operation Content. Every transaction requires the recording of the sender, receiver, amount, time, and associated block information. User ID is utilized to identify the sender and receiver of transactions, while Block ID associates transactions with their respective blocks. The system achieves comprehensive management of user identity, block information, and transaction records through User Table, Block Table, and Transaction Record Table, ensuring the integrity and traceability of blockchain data.

Gold schema:
```
  User(Address, Creation_Time, ID*, Public_Key, Username)  PK(ID)
  Block(Block_Hash, Block_ID*, Block_Size, Creation_Time, Previous_Block_ID)  PK(Block_ID)
  Transaction_Record(Block_ID*, Operation_Content, Operation_Type, Receiver_ID*, Sender_ID*, Transaction_Amount, Transaction_Time*)  PK(Sender_ID,Receiver_ID,Transaction_Time,Block_ID)  Block_ID->Block(Block_ID); Receiver_ID->User(ID); Sender_ID->User(ID)
```
Generated schema:
```
  User(user_id*, username, public_key, address, creation_time)  PK(user_id)
  Block(block_id*, block_hash, creation_time, block_size, previous_block_id)  PK(block_id)  previous_block_id->Block(block_id)
  Transaction(sender_id*, receiver_id*, transaction_amount, transaction_time*, block_id, operation_type, operation_content)  PK(sender_id,receiver_id,transaction_time)  sender_id->User(user_id); receiver_id->User(user_id); block_id->Block(block_id)
```
Differences:
- R rule gold forbids: PK Transaction(sender_id,receiver_id,transaction_time)
- R rule gold forbids: FK Block(previous_block_id) -> Block(block_id)

## 58. 67552f0b13602ec03b41aa15

The student dormitory management system business requirement description:
A student dormitory management system includes functions such as user management, building management, dormitory management, and student management. The system has users with different roles, such as administrators, dormitory managers, students, and maintenance staff. Each user has a unique ID, username, and password. Building information includes building ID, name, type, location, description, and the responsible dormitory manager. Dormitory information includes dormitory ID, name, type, number of beds, belonging building, supporting facilities, and the responsible dormitory manager. Student information includes student ID, name, gender, belonging dormitory, class, etc. Students can submit various applications (bed change, repair, absence registration, check-out application, etc.). The system records application ID, application type, applicant student ID, application content, application time, application status, and administrator's processing opinion. Administrators can process these applications, review and approve or reject them. Dormitory managers can handle students' leave and repair applications, and manage absence registration. Maintenance staff can handle repair applications and record maintenance information. Maintenance records include maintenance record ID, dormitory ID, fault description, repair time, maintenance staff ID, maintenance situation, and completion time. The system also includes announcement management for administrators to publish and manage announcement information. Announcement information includes announcement ID, announcement title, announcement content, release time, and the ID of the administrator who released the announcement.

Gold schema:
```
  User(Password, Role, User_ID*, Username)  PK(User_ID)
  Building(Building_ID*, Description, Dormitory_Supervisor_ID, Location, Name, Type)  PK(Building_ID)  Dormitory_Supervisor_ID->User(User_ID)
  Announcement(Administrator_ID, Announcement_ID*, Content, Release_Time, Title)  PK(Announcement_ID)  Administrator_ID->User(User_ID)
  Dormitory(Building_ID, Dormitory_ID*, Facilities, Name, Number_of_Beds, Type)  PK(Dormitory_ID)  Building_ID->Building(Building_ID)
  Student(Class, Dormitory_ID, Gender, Name, Student_ID*)  PK(Student_ID)  Dormitory_ID->Dormitory(Dormitory_ID)
  Maintenance_Record(Completion_Time, Dormitory_ID, Fault_Description, Maintenance_ID*, Maintenance_Staff_ID, Maintenance_Status, Report_Time)  PK(Maintenance_ID)  Dormitory_ID->Dormitory(Dormitory_ID); Maintenance_Staff_ID->User(User_ID)
  Application(Application_Content, Application_ID*, Application_Time, Application_Type, Processing_Opinion, Processing_Status, Student_ID)  PK(Application_ID)  Student_ID->Student(Student_ID)
```
Generated schema:
```
  User(user_id*, username, password, role)  PK(user_id)
  Building(building_id*, name, type, location, description, manager_id)  PK(building_id)  manager_id->User(user_id)
  Dormitory(dormitory_id*, name, type, bed_count, building_id, facilities, manager_id)  PK(dormitory_id)  building_id->Building(building_id); manager_id->User(user_id)
  Student(student_id*, name, gender, dormitory_id, class)  PK(student_id)  dormitory_id->Dormitory(dormitory_id)
  Application(application_id*, type, student_id, content, time, status, admin_opinion)  PK(application_id)  student_id->Student(student_id)
  MaintenanceRecord(record_id*, dormitory_id, fault_description, repair_time, staff_id, situation, completion_time)  PK(record_id)  dormitory_id->Dormitory(dormitory_id); staff_id->User(user_id)
  Announcement(announcement_id*, title, content, release_time, admin_id)  PK(announcement_id)  admin_id->User(user_id)
```
Differences:
- C Dormitory.Number_of_Beds
- C Maintenance_Record.Maintenance_Status
- C Maintenance_Record.Report_Time

## 59. 67552f0a13602ec03b41a9e2

The database design for an online education platform is as follows: The system includes tables for courses, teachers, students, and learning relationships. The course table records basic information about courses, including course ID, name, description, category, and the teacher ID of the instructor. The teacher table records basic information about teachers, including teacher ID, name, description, and income. The student table records basic information about students, including student ID, name, age, and balance. The learning relationship table records the correspondence between students and courses, including student ID and course ID. The system manages courses, teachers, students, and their relationships through these tables to facilitate online learning and course management functions.

Gold schema:
```
  Teacher(Description, Income, Name, Teacher_ID*)  PK(Teacher_ID)
  Student(Age, Balance, Name, Student_ID*)  PK(Student_ID)
  Course(Category, Course_ID*, Description, Instructor_Teacher_ID, Name)  PK(Course_ID)  Instructor_Teacher_ID->Teacher(Teacher_ID)
  Student_Course_Selection(Course_ID*, Course_Selection_Time*, Student_ID*)  PK(Student_ID,Course_ID,Course_Selection_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)
```
Generated schema:
```
  course(course_id*, name, description, category, teacher_id)  PK(course_id)  teacher_id->teacher(teacher_id)
  teacher(teacher_id*, name, description, income)  PK(teacher_id)
  student(student_id*, name, age, balance)  PK(student_id)
  learning_relationship(student_id*, course_id*)  PK(student_id,course_id)  student_id->student(student_id); course_id->course(course_id)
```
Differences:
- C Student_Course_Selection.Course_Selection_Time
- R rule gold forbids: PK learning_relationship(student_id,course_id)

## 60. 67552f0a13602ec03b41a8f2

User Management Module: Users register by providing information such as username, password, email, and phone number. The system assigns a default role to each user and records the user's registration time and update time. User information can be modified, viewed, or deleted. Each user includes the following Attributes: User ID (Primary key), username, password, email, phone number, role, registration time, and update time.

Credit Management Module: Administrators can create and manage credit records for employees by filling in information such as credit number, credit type, application date, monthly factor, and number of applications. After each credit record is created, the system records the creation time and update time, and allows administrators to modify the credit information. Credit records can also be deleted, and the system records the deletion time. Credit records are associated with the following entities: user, employee, company, and payment. Each credit record includes the following Attributes: credit number (Primary key), credit type, application date, monthly factor, number of applications, creation time, update time, deletion time (nullable), User ID (Foreign key, associated with user table), Employee ID (Foreign key, associated with employee table), Company ID (Foreign key, associated with company table).

Credit Record Status Management Module: The system can manage the status of credit records, and users and administrators can view the current status of credits (such as valid, invalid, terminated, etc.). Each time a credit record is updated, deleted, or activated, the system automatically records the timestamp and operator of the operation to support auditing and historical tracking. Credit record statuses include valid, invalid, terminated, etc.

Company Management Module: Administrators can manage company information, including company name and company address. Each company has the following Attributes: Company ID (Primary key), company name, company address, creation time, update time.

Employee Management Module: Administrators can manage employee information, including employee name, position, and affiliated company. Each employee has the following Attributes: Employee ID (Primary key), employee name, employee position, affiliated Company ID (Foreign key, associated with company table).


Gold schema:
```
  User(Email, Password, Phone_Number, Registration_Time, Role, Update_Time, User_ID*, Username)  PK(User_ID)
  Company(Company_Address, Company_ID*, Company_Name, Creation_Time)  PK(Company_ID)
  Employee(Affiliated_Company_ID, Employee_ID*, Employee_Name, Employee_Position)  PK(Employee_ID)  Affiliated_Company_ID->Company(Company_ID)
  Credit_Record(Application_Date, Creation_Time, Credit_Number*, Credit_Status, Credit_Type, Deletion_Time, Employee_ID, Monthly_Factor, Number_of_Applications, Update_Time, User_ID)  PK(Credit_Number)  Employee_ID->Employee(Employee_ID); User_ID->User(User_ID)
```
Generated schema:
```
  user(user_id*, username, password, email, phone_number, role, registration_time, update_time)  PK(user_id)
  credit_record(credit_number*, credit_type, application_date, monthly_factor, number_of_applications, creation_time, update_time, deletion_time, user_id, employee_id, company_id)  PK(credit_number)  user_id->user(user_id); employee_id->employee(employee_id); company_id->company(company_id)
  credit_record_status(credit_number*, status, operation_time*, operator_id)  PK(credit_number,operation_time)  credit_number->credit_record(credit_number); operator_id->user(user_id)
  company(company_id*, company_name, company_address, creation_time, update_time)  PK(company_id)
  employee(employee_id*, employee_name, employee_position, affiliated_company_id)  PK(employee_id)  affiliated_company_id->company(company_id)
```
Differences:
- C Credit_Record.Credit_Status

## 61. 67552f0a13602ec03b41a902

An education management system is required to manage information on courses, professors, students, and subjects. Each course has a code, total credits, name, and a professor as the course coordinator. Professors may be responsible for different courses and their names and email information are recorded. Subjects need to record the number of credits, subject names, possible equivalent subjects, and manage prerequisite relationships to ensure students have completed relevant prerequisites before enrolling in a subject. The system must also store each course's subjects arranged in different semesters.

For students, the system needs to record their student ID, name, email, courses taken, date of birth, credits completed, and average grade.

Gold schema:
```
  Subject(Credits, Subject_Code*, Subject_Name)  PK(Subject_Code)
  Professor(Email, Name, Professor_ID*)  PK(Professor_ID)
  Student(Average_Grade, Credits_Completed, Date_of_Birth, Email, Name, Student_ID*)  PK(Student_ID)
  Subject_Equivalence(Equivalent_Subject_Code*, Subject_Code*)  PK(Subject_Code,Equivalent_Subject_Code)  Equivalent_Subject_Code->Subject(Subject_Code); Subject_Code->Subject(Subject_Code)
  Subject_Prerequisites(Prerequisite_Subject*, Related_Subject*)  PK(Prerequisite_Subject,Related_Subject)  Prerequisite_Subject->Subject(Subject_Code); Related_Subject->Subject(Subject_Code)
  Course(Course_Code*, Name, Responsible_Professor, Total_Credits)  PK(Course_Code)  Responsible_Professor->Professor(Professor_ID)
  Course_Assignment(Course_Code*, Semester*, Subject_Code*)  PK(Course_Code,Subject_Code,Semester)  Course_Code->Course(Course_Code); Subject_Code->Subject(Subject_Code)
  Student_Course_Enrollment(Course_Code*, Course_Grade, Student_ID*)  PK(Student_ID,Course_Code)  Course_Code->Course(Course_Code); Student_ID->Student(Student_ID)
```
Generated schema:
```
  professor(professor_id*, name, email)  PK(professor_id)
  course(course_code*, total_credits, name, coordinator_id)  PK(course_code)  coordinator_id->professor(professor_id)
  subject(subject_id*, name, credits, equivalent_subject_id)  PK(subject_id)  equivalent_subject_id->subject(subject_id)
  prerequisite(subject_id*, prerequisite_subject_id*)  PK(subject_id,prerequisite_subject_id)  subject_id->subject(subject_id); prerequisite_subject_id->subject(subject_id)
  course_subject(course_code*, subject_id*, semester*)  PK(course_code,subject_id,semester)  course_code->course(course_code); subject_id->subject(subject_id)
  student(student_id*, name, email, date_of_birth, credits_completed, average_grade)  PK(student_id)
  enrollment(student_id*, subject_id*)  PK(student_id,subject_id)  student_id->student(student_id); subject_id->subject(subject_id)
```
Differences:
- T Student_Course_Enrollment(Course_Code, Course_Grade, Student_ID)
- C Subject_Prerequisites.Related_Subject

## 62. 67552f0a13602ec03b41a835

A business services company manages multiple contracts, each contract has a Contract ID, Customer, Service Content, Start Time, End Time, and Contract Amount.
Customers have a Customer ID, Name, Phone, and Email.
The company needs to record the payment status of contracts, each payment must record the Payment Date and Payment Amount.

Gold schema:
```
  Customer(Customer_ID*, Email, Name, Phone)  PK(Customer_ID)
  Contract(Contract_Amount, Contract_ID*, Customer_ID, End_Time, Service_Content, Start_Time)  PK(Contract_ID)  Customer_ID->Customer(Customer_ID)
  Payment_Record(Contract_ID, Payment_Amount, Payment_Date, Payment_ID*)  PK(Payment_ID)  Contract_ID->Contract(Contract_ID)
```
Generated schema:
```
  Customer(customer_id*, name, phone, email)  PK(customer_id)
  Contract(contract_id*, customer_id, service_content, start_time, end_time, contract_amount)  PK(contract_id)  customer_id->Customer(customer_id)
  Payment(contract_id*, payment_date*, payment_amount)  PK(contract_id,payment_date)  contract_id->Contract(contract_id)
```
Differences:
- C Payment_Record.Payment_ID
- R rule gold forbids: PK Payment(contract_id,payment_date)

## 63. 67552f0b13602ec03b41aae9

The business requirements description for the ordering system is as follows: Enterprise employees can view menus and place orders through the system, while restaurant staff are responsible for preparing meals, generating payment requests, and requesting meal deliveries. The enterprise has multiple employees, each with an employee ID, name, phone number, and address. The system offers multiple menu items, each with a dish ID, dish name, price, and special offer indicator. Registered enterprise employees can place orders, with each order having an order number, employee ID, menu number, quantity, total price, delivery time, delivery address, and payment method. Each order requires recording delivery information, including a delivery record ID, order ID, delivery time, and delivery person ID. Delivery personnel have a delivery person ID, name, phone number, and address. Restaurant staff generate payment requests based on orders, with each payment request containing an order ID, employee ID, payment status, and payment amount.

Gold schema:
```
  Enterprise_Employee(Employee_Address, Employee_ID*, Employee_Name, Employee_Phone)  PK(Employee_ID)
  Menu(Dish_ID*, Dish_Name, Dish_Price, Dish_Special_Offer_Indicator)  PK(Dish_ID)
  Delivery_Person(Delivery_Person_Address, Delivery_Person_ID*, Delivery_Person_Name, Delivery_Person_Phone)  PK(Delivery_Person_ID)
  Order(Delivery_Address, Delivery_Time, Order_ID*, Order_Payment_Method, Order_Total_Price, Ordering_Employee)  PK(Order_ID)  Ordering_Employee->Enterprise_Employee(Employee_ID)
  Order_Dish(Dish_ID*, Dish_Quantity, Order_ID*)  PK(Order_ID,Dish_ID)  Dish_ID->Menu(Dish_ID); Order_ID->Order(Order_ID)
  Delivery_Record(Delivery_Order_ID, Delivery_Record_ID*, Delivery_Time, Responsible_Delivery_Person_ID)  PK(Delivery_Record_ID)  Delivery_Order_ID->Order(Order_ID); Responsible_Delivery_Person_ID->Delivery_Person(Delivery_Person_ID)
  Payment_Request(Paying_Employee_ID, Paying_Order_ID, Payment_Request_ID*, Request_Payment_Amount, Request_Payment_Status)  PK(Payment_Request_ID)  Paying_Employee_ID->Enterprise_Employee(Employee_ID); Paying_Order_ID->Order(Order_ID)
```
Generated schema:
```
  Employee(employee_id*, name, phone_number, address)  PK(employee_id)
  Menu_Item(dish_id*, dish_name, price, special_offer_indicator)  PK(dish_id)
  Order(order_number*, employee_id, menu_number, quantity, total_price, delivery_time, delivery_address, payment_method)  PK(order_number)  employee_id->Employee(employee_id); menu_number->Menu_Item(dish_id)
  Delivery_Record(delivery_record_id*, order_id, delivery_time, delivery_person_id)  PK(delivery_record_id)  order_id->Order(order_number); delivery_person_id->Delivery_Person(delivery_person_id)
  Delivery_Person(delivery_person_id*, name, phone_number, address)  PK(delivery_person_id)
  Payment_Request(order_id*, employee_id*, payment_status, payment_amount)  PK(order_id,employee_id)  order_id->Order(order_number); employee_id->Employee(employee_id)
```
Differences:
- T Order_Dish(Dish_ID, Dish_Quantity, Order_ID)
- C Payment_Request.Payment_Request_ID
- R rule gold forbids: PK Payment_Request(order_id,employee_id)

## 64. 67552f0a13602ec03b41a7a3

A social security organization requires the management of social security information, including the basic information of the insured, types of social security, payment details, and receipt details. The insured's information includes Social Security ID, name, gender, date of birth, identity card number, and contact information; the social security types include a type ID, name, and description; payment details record the time, amount, and payer of each payment; receipt details record the time, amount, and recipient of each receipt.

Gold schema:
```
  Insured_Person(Contact_Information, Date_of_Birth, Gender, Identity_Card_Number, Name, Social_Security_ID*)  PK(Social_Security_ID)
  Social_Security_Type(Description, Name, Type_ID*)  PK(Type_ID)
  Insured_Person_Payment(Payer, Payment_Amount, Payment_ID*, Payment_Time, Social_Security_ID*, Type_ID*)  PK(Payment_ID,Social_Security_ID,Type_ID)  Social_Security_ID->Insured_Person(Social_Security_ID); Type_ID->Social_Security_Type(Type_ID)
  Insured_Person_Receipt(Receipt_Amount, Receipt_ID*, Receipt_Time, Recipient, Social_Security_ID*, Type_ID*)  PK(Receipt_ID,Social_Security_ID,Type_ID)  Social_Security_ID->Insured_Person(Social_Security_ID); Type_ID->Social_Security_Type(Type_ID)
```
Generated schema:
```
  insured(social_security_id*, name, gender, date_of_birth, identity_card_number, contact_information)  PK(social_security_id)
  social_security_type(type_id*, name, description)  PK(type_id)
  payment(payment_time*, amount, payer_id*, type_id*)  PK(payment_time,payer_id,type_id)  payer_id->insured(social_security_id); type_id->social_security_type(type_id)
  receipt(receipt_time*, amount, recipient_id*, type_id*)  PK(receipt_time,recipient_id,type_id)  recipient_id->insured(social_security_id); type_id->social_security_type(type_id)
```
Differences:
- C Insured_Person_Payment.Payer
- C Insured_Person_Payment.Payment_ID
- C Insured_Person_Receipt.Receipt_ID
- C Insured_Person_Receipt.Recipient
- R rule gold forbids: PK payment(payment_time,payer_id,type_id)
- R rule gold forbids: PK receipt(receipt_time,recipient_id,type_id)

## 65. 67552f0a13602ec03b41a999

This is a Product Management System, mainly used for managing products, staff, suppliers, and customer information. For product information management, the system records basic product information, including product ID, product name, price, and inventory quantity. For staff management, the system maintains employee basic information, including employee ID and name, while also recording employee position, employment status, and department information. For supplier management, the system manages supplier basic information, including supplier ID and name, and records supplier addresses and types of products supplied. For customer management, the system maintains customer basic information, including customer ID and name.


Gold schema:
```
  Product(Inventory_quantity, Price, Product_ID*, Product_name, Supplier)  PK(Product_ID)
  Supplier(Address, Name, Supplier_ID*)  PK(Supplier_ID)
  Staff(Department, Employee_ID*, Employment_status, Name, Position)  PK(Employee_ID)
  Customer(Customer_ID*, Name)  PK(Customer_ID)
  Supplier_product(Product_ID*, Supplier_ID*)  PK(Supplier_ID,Product_ID)  Product_ID->Product(Product_ID); Supplier_ID->Supplier(Supplier_ID)
```
Generated schema:
```
  Product(product_id*, product_name, price, inventory_quantity)  PK(product_id)
  Staff(employee_id*, employee_name, position, employment_status, department)  PK(employee_id)
  Supplier(supplier_id*, supplier_name, address, product_type)  PK(supplier_id)
  Customer(customer_id*, customer_name)  PK(customer_id)
```
Differences:
- T Supplier_product(Product_ID, Supplier_ID)
- C Product.Supplier

## 66. 67552f0a13602ec03b41a82a

The Technical Document Management Department manages multiple technical documents, and each document is written by multiple authors. A document has a Document ID, Title, Creation Date, and Version Number. An author has an ID, Name, Date of Birth, Gender, Phone Number, and Position. The document version record needs to record the Modification ID, Document ID, Version Number, Modification Date, Modifying Author, and Modification Content.

Gold schema:
```
  Document(Creation_Date, Document_ID*, Title, Version_Number)  PK(Document_ID)
  Author(Author_ID*, Date_of_Birth, Gender, Name, Phone_Number, Position)  PK(Author_ID)
  Modification_Record(Document_ID*, Modification_Content, Modification_Date*, Modifying_Author_ID*, Version_Number)  PK(Document_ID,Modification_Date,Modifying_Author_ID)  Document_ID->Document(Document_ID); Modifying_Author_ID->Author(Author_ID)
```
Generated schema:
```
  Document(document_id*, title, creation_date, version_number)  PK(document_id)
  Author(author_id*, name, date_of_birth, gender, phone_number, position)  PK(author_id)
  Document_Version(modification_id*, document_id, version_number, modification_date, modifying_author, modification_content)  PK(modification_id)  document_id->Document(document_id); modifying_author->Author(author_id)
```
Differences:
- R gold rule not enforced: PK Document_Version(document_id,modification_date,modifying_author)

## 67. 67552f0a13602ec03b41a971

Database design for a company is as follows:
The company has multiple corporate and individual clients.
Corporate client information includes corporate tax ID, corporate name, postal code, corporate size, and corporate type.
Individual client information includes person's name, date of birth, and personal tax ID.
Each client can be a corporate client or an individual client, and client information is stored in corresponding tables.
The company conducts several projects, project information includes project value, start date, end date, project status, service type, and whether it is a digital project.
Projects contain multiple members, member information includes name, position, domain, date of hire, and date of departure, and members can participate in multiple projects simultaneously.

Gold schema:
```
  Customer(Customer_ID*, Customer_Type)  PK(Customer_ID)
  Project(End_Date, Is_Digital_Project, Project_ID*, Project_Status, Project_Value, Service_Type, Start_Date)  PK(Project_ID)
  Member(Date_of_Departure, Date_of_Hire, Domain, Member_ID*, Name, Position)  PK(Member_ID)
  Corporate_Customer(Corporate_Name, Corporate_Size, Corporate_Tax_ID*, Corporate_Type, Customer_ID, Postal_Code)  PK(Corporate_Tax_ID)  Customer_ID->Customer(Customer_ID)
  Individual_Customer(Customer_ID, Date_of_Birth, Name, Personal_Tax_ID*)  PK(Personal_Tax_ID)  Customer_ID->Customer(Customer_ID)
  Project_Member_Relationship(Member_ID*, Project_ID*)  PK(Project_ID,Member_ID)  Member_ID->Member(Member_ID); Project_ID->Project(Project_ID)
```
Generated schema:
```
  corporate_clients(corporate_tax_id*, corporate_name, postal_code, corporate_size, corporate_type)  PK(corporate_tax_id)
  individual_clients(person_name, date_of_birth, personal_tax_id*)  PK(personal_tax_id)
  projects(project_id*, project_value, start_date, end_date, project_status, service_type, is_digital)  PK(project_id)
  project_members(project_id*, member_name*, position, domain, date_of_hire*, date_of_departure)  PK(project_id,member_name,date_of_hire)  project_id->projects(project_id)
```
Differences:
- T Customer(Customer_ID, Customer_Type)
- T Project_Member_Relationship(Member_ID, Project_ID)
- C Corporate_Customer.Customer_ID
- C Individual_Customer.Customer_ID
- R gold rule not enforced: PK project_members(project_id)
- R rule gold forbids: PK project_members(project_id,member_name,date_of_hire)
- R rule gold forbids: FK project_members(project_id) -> projects(project_id)

## 68. 67552f0a13602ec03b41a9bb

The database shall serve as a school sports event management system, managing information on various events, participants, results, and awards. It includes the following information:  

Records of participating students' basic information: Student ID, Name, Gender, Grade, Class, Contact Information  

Records of various school sports events: Event ID, Event Name, Event Type (such as running, long jump, throwing, etc.), Event Time  

Records of students registering for events: Student ID, Event ID, Registration Time  

Records of students' results in each event: Student ID, Event ID, Result, Event Date

Gold schema:
```
  Student(Class, Contact_Information, Gender, Grade, Name, Student_ID*)  PK(Student_ID)
  Event(Competition_Rules, Event_ID*, Event_Time, Name, Number_of_Participants)  PK(Event_ID)
  Competition_Status(Competition_Result, Event_ID*, Registration_Time*, Student_ID*)  PK(Student_ID,Event_ID,Registration_Time)  Event_ID->Event(Event_ID); Student_ID->Student(Student_ID)
```
Generated schema:
```
  Student(student_id*, name, gender, grade, class, contact_information)  PK(student_id)
  Event(event_id*, event_name, event_type, event_time)  PK(event_id)
  Registration(student_id*, event_id*, registration_time)  PK(student_id,event_id)  student_id->Student(student_id); event_id->Event(event_id)
  Result(student_id*, event_id*, result, event_date)  PK(student_id,event_id)  student_id->Student(student_id); event_id->Event(event_id)
```
Differences:
- C Event.Competition_Rules
- C Event.Number_of_Participants
- C Competition_Status.Competition_Result
- R rule gold forbids: PK Registration(student_id,event_id)

## 69. 67552f0b13602ec03b41aa10

This is a comprehensive system management platform. For user management, the system maintains basic user information including user ID, username, password, phone number, and email, while recording user status information including account status, last login time, and login IP. For system management, the platform maintains basic system information including system ID, system name, system domain, and access time, records system configuration information including callback URL, secret key, and token validity period, and manages system status including whether enabled and whether approval is required. For login records, the system maintains basic login information including user ID, system ID, login time, and login IP, records session information including token and expiration time, and manages login status including validity and logout time. For system authorization relationships, the platform maintains authorization information including user ID, system ID, and authorization time, and manages authorization status including whether effective and expiration time.


Gold schema:
```
  User(Account_status, Email, Last_login_time, Login_IP, Password, Phone_number, User_ID*, Username)  PK(User_ID)
  System(Access_time, Approval_required, Callback_URL, Enabled, Secret_key, System_ID*, System_domain, System_name, Token_validity_period)  PK(System_ID)
  Login_record(Expiration_time, Login_IP, Login_time, Logout_time, System_ID*, Token, User_ID*, Valid)  PK(User_ID,System_ID)  System_ID->System(System_ID); User_ID->User(User_ID)
  System_authorization(Authorization_time, Effective, Expiration_time, System_ID*, User_ID*)  PK(User_ID,System_ID)  System_ID->System(System_ID); User_ID->User(User_ID)
```
Generated schema:
```
  users(user_id*, username, password, phone_number, email, account_status, last_login_time, login_ip)  PK(user_id)
  systems(system_id*, system_name, system_domain, access_time, callback_url, secret_key, token_validity_period, is_enabled, is_approval_required)  PK(system_id)
  login_records(user_id*, system_id*, login_time*, login_ip, token, expiration_time, is_valid, logout_time)  PK(user_id,system_id,login_time)  user_id->users(user_id); system_id->systems(system_id)
  authorizations(user_id*, system_id*, authorization_time, is_effective, expiration_time)  PK(user_id,system_id)  user_id->users(user_id); system_id->systems(system_id)
```
Differences:
- R gold rule not enforced: PK login_records(user_id,system_id)
- R rule gold forbids: PK login_records(user_id,system_id,login_time)

## 70. 67552f0a13602ec03b41a7ab

Agricultural Product Warehouse Management System requires managing multiple warehouses, where each warehouse can store various agricultural products. Agricultural products in a warehouse may have the same name, depending on the cultural differences of different regions.  
Each warehouse has a Warehouse ID, name, address, capacity, and current inventory.  
Each type of agricultural product has a Product ID, name, specification, date of storage, date of dispatch, quantity stored, quantity dispatched, and current inventory.  
Each storage record includes Warehouse ID, Product ID, storage date, quantity stored, and operator.  
Each dispatch record includes Warehouse ID, Product ID, dispatch date, quantity dispatched, and operator.

Gold schema:
```
  Warehouse(Address, Capacity, Current_Inventory, Warehouse_ID*, Warehouse_Name)  PK(Warehouse_ID)
  Product(Product_ID*, Product_Inventory, Product_Name, Specification)  PK(Product_ID)
  Product_Circulation_Record(Change_Quantity, Date, Operator, Product_ID, Record_ID*, Warehouse_ID)  PK(Record_ID)  Warehouse_ID->Warehouse(Warehouse_ID); Warehouse_ID->Product(Product_ID)
```
Generated schema:
```
  Warehouse(warehouse_id*, name, address, capacity, current_inventory)  PK(warehouse_id)
  Product(product_id*, name, specification, date_of_storage, date_of_dispatch, quantity_stored, quantity_dispatched, current_inventory)  PK(product_id)
  StorageRecord(warehouse_id*, product_id*, storage_date*, quantity_stored, operator)  PK(warehouse_id,product_id,storage_date)  warehouse_id->Warehouse(warehouse_id); product_id->Product(product_id)
  DispatchRecord(warehouse_id*, product_id*, dispatch_date*, quantity_dispatched, operator)  PK(warehouse_id,product_id,dispatch_date)  warehouse_id->Warehouse(warehouse_id); product_id->Product(product_id)
```
Differences:
- C Product_Circulation_Record.Change_Quantity
- C Product_Circulation_Record.Record_ID
- R gold rule not enforced: FK DispatchRecord(warehouse_id) -> Product(product_id)
- R rule gold forbids: PK DispatchRecord(warehouse_id,product_id,dispatch_date)
- R rule gold forbids: FK DispatchRecord(product_id) -> Product(product_id)

## 71. 67552f0a13602ec03b41a99a

The above picture depicts a hospital management system. The main functions of the system may include:

1. Patient information management: including name, gender, age, contact information, etc.
2. Diagnosis and treatment management: record the patient's diagnosis and treatment information.
3. Ward management: manage ward information.
4. Registration category management: manage different types of registration information.
5. Drug management: manage drug information.
6. Drug list management: record the patient's medication information.

Gold schema:
```
  patient(age, contact_information, gender, name, patient_ID*, patient_s_treatment_information, registration_category_ID, ward_ID)  PK(patient_ID)
  ward(ward_ID*, ward_information)  PK(ward_ID)
  registration_category(registration_category_ID*, registration_information)  PK(registration_category_ID)
  drug(drug_ID*, drug_information)  PK(drug_ID)
  prescription(drug_ID*, patient_ID*)  PK(drug_ID,patient_ID)  drug_ID->drug(drug_ID); patient_ID->patient(patient_ID)
```
Generated schema:
```
  Patient(patient_id*, name, gender, age, contact_info)  PK(patient_id)
  Ward(ward_id*, ward_name, capacity)  PK(ward_id)
  RegistrationCategory(category_id*, category_name, description)  PK(category_id)
  Drug(drug_id*, drug_name, dosage_form, price)  PK(drug_id)
  DiagnosisTreatment(patient_id*, diagnosis_date*, diagnosis_result, treatment_plan, ward_id, category_id)  PK(patient_id,diagnosis_date)  patient_id->Patient(patient_id); ward_id->Ward(ward_id); category_id->RegistrationCategory(category_id)
  DrugList(patient_id*, drug_id*, prescription_date*, quantity, instructions)  PK(patient_id,drug_id,prescription_date)  patient_id->Patient(patient_id); drug_id->Drug(drug_id)
```
Differences:
- T prescription(drug_ID, patient_ID)
- C patient.patient_s_treatment_information
- C patient.registration_category_ID
- C patient.ward_ID
- C registration_category.registration_information

## 72. 67552f0a13602ec03b41a8b7

This is a permission management system for managing and controlling user roles and menu permissions in an application. The system supports adding, deleting, and modifying user information, including username, password, first name, and last name. For role management, the system can add, delete, and modify role information, including role name and unique identifier, and supports assigning roles to users. For menu management, the system allows adding, deleting, and modifying application menu items, including menu ID, parent menu ID, label, and relative URL, while supporting the construction of menu tree structures for multi-level menus. For permission management, the system supports assigning menu permissions to roles, controlling which menu items roles can access, and dynamically generating accessible menus based on user roles. Through access control functionality, the system controls user access to different features in the application based on user permissions.


Gold schema:
```
  Role(Role_ID*, Role_name)  PK(Role_ID)
  Menu(Label, Menu_ID*, Parent_menu_ID, Relative_URL)  PK(Menu_ID)  Parent_menu_ID->Menu(Menu_ID)
  User(First_name, Last_name, Password, Role_ID, User_ID*, Username)  PK(User_ID)  Role_ID->Role(Role_ID)
```
Generated schema:
```
  users(user_id*, username, password, first_name, last_name)  PK(user_id)
  roles(role_id*, role_name)  PK(role_id)
  menus(menu_id*, parent_menu_id, label, relative_url)  PK(menu_id)  parent_menu_id->menus(menu_id)
  user_roles(user_id*, role_id*)  PK(user_id,role_id)  user_id->users(user_id); role_id->roles(role_id)
  role_permissions(role_id*, menu_id*)  PK(role_id,menu_id)  role_id->roles(role_id); menu_id->menus(menu_id)
```
Differences:
- C User.Role_ID

## 73. 67552f0b13602ec03b41aab7

Business Requirements Description:
Group Company Business Operations Database System:
1.Mall Management: The system records basic information for each mall, including mall ID, mall name, address, and contact number.
2.Department Management: Each mall contains different departments. The system records information for each department, including department ID, department name, location distribution, and contact number.
3.Employee Management: Each department hires multiple employees to handle daily affairs, and each employee can only belong to one department. The system records each employee’s information, including employee ID, name, position, phone number, and salary. Each department has a manager, and the system records the manager’s tenure.
4.Emergency Contact Management: The system requires that each employee must and can only register one emergency contact’s name and phone number.

Gold schema:
```
  Mall(Address, Contact_Number, Mall_ID*, Mall_Name)  PK(Mall_ID)
  Department(Contact_Number, Department_ID*, Department_Name, Location_Distribution, Mall_ID, Manager_Employee_ID, Tenure)  PK(Department_ID)  Mall_ID->Mall(Mall_ID); Manager_Employee_ID->Employee(Employee_ID)
  Employee(Department_ID, Emergency_Contact_Name, Emergency_Contact_Phone, Employee_ID*, Name, Phone_Number, Position, Salary)  PK(Employee_ID)  Department_ID->Department(Department_ID)
```
Generated schema:
```
  Mall(mall_id*, mall_name, address, contact_number)  PK(mall_id)
  Department(department_id*, department_name, location_distribution, contact_number, mall_id)  PK(department_id)  mall_id->Mall(mall_id)
  Employee(employee_id*, name, position, phone_number, salary, department_id, manager_tenure)  PK(employee_id)  department_id->Department(department_id)
  EmergencyContact(employee_id*, contact_name, contact_phone)  PK(employee_id)  employee_id->Employee(employee_id)
```
Differences:
- C Department.Manager_Employee_ID
- C Department.Tenure
- C Employee.Emergency_Contact_Name
- C Employee.Emergency_Contact_Phone

## 74. 67552f0a13602ec03b41a8d9

This is an online survey system. For administrator management, the system maintains administrator information including name, phone number, account, and password. Administrators can register, log in to the system, create, edit, delete surveys, and view survey statistics. For survey management, the system supports creating surveys, setting survey title, description, access restrictions, start and end times, access rules (public or password-protected), survey status (created, in progress, ended), survey logo URL and background image URL, anonymity settings, etc. Surveys can be associated with multiple questions. For question management, the system supports creating different types of questions (single choice, multiple choice, text, text area), setting question title, description, required status, validation type, display order, display style, evaluation status, evaluation score, etc. Questions can be associated with multiple options. For option management, the system supports creating options for questions, setting option content, display order, correct answer status, etc. Options can be single or multiple choice type. For answer recording, the system records users' answers to single or multiple choice questions, including option ID, answer type, submission time, respondent information, and also records users' answers to text questions, including question ID, answer content, submission time, and respondent information.

Gold schema:
```
  Administrator(Account, Administrator_ID*, Name, Password, Phone_number)  PK(Administrator_ID)
  Survey(Access_restriction, Access_rule, Anonymous, Background_image_URL, Description, End_time, Start_time, Survey_ID*, Survey_logo_URL, Survey_status, Survey_title)  PK(Survey_ID)
  Question(Description, Display_order, Display_style, Evaluation_score, For_evaluation, Question_ID*, Question_title, Question_type, Required, Survey_ID, Validation_type)  PK(Question_ID)  Survey_ID->Survey(Survey_ID)
  Option(Display_order, Is_correct_answer, Option_ID*, Option_content, Question_ID)  PK(Option_ID)  Question_ID->Question(Question_ID)
  Text_answer_record(Answer_ID*, Answer_content, Question_ID, Respondent_information, Submission_time)  PK(Answer_ID)  Question_ID->Question(Question_ID)
  Choice_answer_record(Answer_ID*, Answer_type, Option_ID, Respondent_information, Submission_time)  PK(Answer_ID)  Option_ID->Option(Option_ID)
```
Generated schema:
```
  administrator(account*, password, name, phone_number)  PK(account)
  survey(survey_id*, title, description, access_restriction, start_time, end_time, access_rule, status, logo_url, background_image_url, anonymity_setting, admin_account)  PK(survey_id)  admin_account->administrator(account)
  question(question_id*, survey_id, type, title, description, required_status, validation_type, display_order, display_style, evaluation_status, evaluation_score)  PK(question_id)  survey_id->survey(survey_id)
  option(option_id*, question_id, content, display_order, is_correct)  PK(option_id)  question_id->question(question_id)
  answer_choice(question_id*, option_id*, answer_type, submission_time*, respondent_info*)  PK(question_id,option_id,submission_time,respondent_info)  question_id->question(question_id); option_id->option(option_id)
  answer_text(question_id*, answer_content, submission_time*, respondent_info*)  PK(question_id,submission_time,respondent_info)  question_id->question(question_id)
```
Differences:
- C Administrator.Administrator_ID
- C Text_answer_record.Answer_ID
- R gold rule not enforced: PK answer_choice(question_id)
- R rule gold forbids: PK administrator(account)
- R rule gold forbids: PK answer_choice(question_id,option_id,submission_time,respondent_info)
- R rule gold forbids: PK answer_text(question_id,submission_time,respondent_info)
- R rule gold forbids: FK answer_choice(question_id) -> question(question_id)

## 75. 67552f0a13602ec03b41a80e

The database is an advertising management system, whose main function is to manage the broadcast of advertisements and track the advertising broadcast data of customers. The following is a specific description of the requirements:
Advertising management: The system can manage the basic information of multiple advertisements, including the name, content, duration, etc. of the advertisement. Each advertisement can have a different broadcast schedule.

Customer management: The system can record the basic information of customers, including name, email and contact number.

Advertising broadcast tracking: The system tracks the detailed information of each advertisement broadcast, including the start time, end time, broadcast duration, ratings, etc. of the advertisement.

Gold schema:
```
  Advertisement(Advertisement_Content, Advertisement_Duration, Advertisement_ID*, Advertisement_Name)  PK(Advertisement_ID)
  Client(Client_Email, Client_ID*, Client_Name, Client_Phone)  PK(Client_ID)
  Play_Advertisement(Advertisement_ID*, Client_ID*, End_Time, Play_Duration, Start_Time, Viewership_Rating)  PK(Advertisement_ID,Client_ID)  Advertisement_ID->Advertisement(Advertisement_ID); Client_ID->Client(Client_ID)
```
Generated schema:
```
  advertisement(ad_id*, name, content, duration)  PK(ad_id)
  customer(customer_id*, name, email, contact_number)  PK(customer_id)
  broadcast_schedule(schedule_id*, ad_id, start_time, end_time)  PK(schedule_id)  ad_id->advertisement(ad_id)
  broadcast_record(record_id*, ad_id, start_time, end_time, broadcast_duration, ratings)  PK(record_id)  ad_id->advertisement(ad_id)
```
Differences:
- C Client.Client_Phone
- R gold rule not enforced: FK broadcast_record(record_id) -> customer(customer_id)
- R rule gold forbids: PK broadcast_record(record_id)

## 76. 67552f0a13602ec03b41a84a

The futures company employs multiple traders, each of whom is assigned a unique trader ID, name, hire date, and contact number. Traders execute futures transactions for clients, with each client identified by a client ID, name, ID number, and contact number. Each transaction must record the futures code, transaction type (buy, sell), transaction quantity, transaction price, and transaction time. Additionally, the futures company shall maintain records of each trader's transaction performance and the risk level of each client.

Gold schema:
```
  Trader(Contact_Number, Hire_Date, Name, Trader_ID*)  PK(Trader_ID)
  Client(Client_ID*, Client_Name, Contact_Number, ID_Number, Risk_Level)  PK(Client_ID)
  Transaction(Client_ID*, Futures_Code*, Trader_ID*, Transaction_Price, Transaction_Quantity, Transaction_Time, Transaction_Type)  PK(Trader_ID,Client_ID,Futures_Code)  Client_ID->Client(Client_ID); Trader_ID->Trader(Trader_ID)
```
Generated schema:
```
  trader(trader_id*, name, hire_date, contact_number, performance)  PK(trader_id)
  client(client_id*, name, id_number, contact_number, risk_level)  PK(client_id)
  transaction(trader_id*, client_id*, futures_code*, transaction_type, transaction_quantity, transaction_price, transaction_time*)  PK(trader_id,client_id,futures_code,transaction_time)  trader_id->trader(trader_id); client_id->client(client_id)
```
Differences:
- R gold rule not enforced: PK transaction(trader_id,client_id,futures_code)
- R rule gold forbids: PK transaction(trader_id,client_id,futures_code,transaction_time)

## 77. 67552f0a13602ec03b41a842

An oil company owns multiple oil and gas fields, each with multiple pipelines. The pipelines have information such as pipeline ID, starting point, ending point, length, and maintenance records. Oil and gas fields have information including field ID, name, location, and person in charge. For each pipeline maintenance, the system needs to record maintenance date, maintenance content, maintenance personnel, and maintenance cost. This information system should be able to perform statistical analysis on pipeline maintenance.


Gold schema:
```
  Oil_and_gas_field(Field_ID*, Location, Name, Person_in_charge)  PK(Field_ID)
  Pipeline(Ending_point, Length, Pipeline_ID*, Starting_point)  PK(Pipeline_ID)
  Maintenance_record(Maintenance_ID*, Maintenance_content, Maintenance_cost, Maintenance_date, Maintenance_personnel, Pipeline_ID)  PK(Maintenance_ID)  Pipeline_ID->Pipeline(Pipeline_ID)
```
Generated schema:
```
  oil_gas_field(field_id*, name, location, person_in_charge)  PK(field_id)
  pipeline(pipeline_id*, starting_point, ending_point, length, field_id)  PK(pipeline_id)  field_id->oil_gas_field(field_id)
  maintenance_record(pipeline_id*, maintenance_date*, maintenance_content, maintenance_personnel, maintenance_cost)  PK(pipeline_id,maintenance_date)  pipeline_id->pipeline(pipeline_id)
```
Differences:
- C Maintenance_record.Maintenance_ID
- R rule gold forbids: PK maintenance_record(pipeline_id,maintenance_date)

## 78. 67552f0a13602ec03b41a8d7

E-commerce Management System Business Requirement Description: The e-commerce platform manages customer information and order information. Each customer has a unique phone number, last name, first name, resource ID, and address. Each resource has a unique resource ID, resource name, and resource type. The customer address includes address ID, country, city, postal code, district, and street address. Customers can place multiple orders, each containing an order ID, amount, currency, resource ID, start time, type, and customer ID. An order includes only one resource ID. The system needs to record detailed information of each customer and their address and manage the customer's order information.

Gold schema:
```
  Address(Address_ID*, City, Country, District, Postal_Code, Street_Address)  PK(Address_ID)
  Resource(Resource_ID*, Resource_Name, Resource_Type)  PK(Resource_ID)
  Customer(Address_ID, Customer_ID*, First_Name, Last_Name, Phone_Number, Resource_ID)  PK(Customer_ID)  Address_ID->Address(Address_ID); Resource_ID->Resource(Resource_ID)
  Order(Amount, Currency, Customer_ID, Order_ID*, Resource_ID, Start_Time, Type)  PK(Order_ID)  Customer_ID->Customer(Customer_ID); Resource_ID->Resource(Resource_ID)
```
Generated schema:
```
  Customer(phone_number*, last_name, first_name, resource_id, address_id)  PK(phone_number)  resource_id->Resource(resource_id); address_id->Address(address_id)
  Address(address_id*, country, city, postal_code, district, street_address)  PK(address_id)
  Resource(resource_id*, resource_name, resource_type)  PK(resource_id)
  Order(order_id*, amount, currency, resource_id, start_time, type, customer_id)  PK(order_id)  resource_id->Resource(resource_id); customer_id->Customer(phone_number)
```
Differences:
- C Customer.Customer_ID
- R rule gold forbids: PK Customer(phone_number)
- R rule gold forbids: FK Order(customer_id) -> Customer(phone_number)

## 79. 67552f0b13602ec03b41aad7

The business requirements for the order processing system are described as follows: The enterprise has multiple customers, each with a customer ID, name, and contact information. The enterprise offers a variety of products, each with a product ID, product name, price, and inventory quantity. Customers can place orders, with each order having an order ID, product ID, customer ID who placed the order, order quantity, and order status. An order can include multiple products. For each order, a picking list is generated, which includes a picking list ID, order ID, product ID, picking quantity, and picking status. Based on the order and customer information, a delivery order is generated, which includes a delivery order ID, order ID, delivery time, and delivery status. Based on the order and customer information, a customer invoice is generated, which includes an invoice ID, order ID, invoice amount, and invoice date. Based on the customer and order information, an accounts receivable report is generated, which includes a report ID, order ID, receivable amount, and report date. The system ensures the entire process from customer order placement to product delivery and invoice generation is efficient and accurate through the collaborative work of multiple modules.

Gold schema:
```
  Customer(Customer_Contact_Information, Customer_ID*, Customer_Name)  PK(Customer_ID)
  Product(Product_ID*, Product_Inventory_Quantity, Product_Name, Product_Price)  PK(Product_ID)
  Order(Order_ID*, Order_Status, Ordering_Customer_ID)  PK(Order_ID)  Ordering_Customer_ID->Customer(Customer_ID)
  Ordered_Product(Order_ID*, Ordered_Product_ID*, Ordered_Quantity)  PK(Order_ID,Ordered_Product_ID)  Order_ID->Order(Order_ID); Ordered_Product_ID->Product(Product_ID)
  Picking_List(Order_ID, Picking_List_ID*, Picking_Status)  PK(Picking_List_ID)  Order_ID->Order(Order_ID)
  Delivery_Order(Delivery_Order_ID*, Delivery_Status, Delivery_Time)  PK(Delivery_Order_ID)  Delivery_Order_ID->Order(Order_ID)
  Customer_Invoice(Customer_Invoice_ID*, Invoice_Amount, Invoice_Date, Order_ID)  PK(Customer_Invoice_ID)  Order_ID->Order(Order_ID)
  Accounts_Receivable_Report(Order_ID, Receivable_Amount, Report_Date, Report_ID*)  PK(Report_ID)  Order_ID->Order(Order_ID)
  Picked_Product(Picked_Product_ID*, Picked_Product_Quantity, Picking_List_ID*)  PK(Picking_List_ID,Picked_Product_ID)  Picked_Product_ID->Product(Product_ID); Picking_List_ID->Picking_List(Picking_List_ID)
```
Generated schema:
```
  Customer(customer_id*, name, contact_info)  PK(customer_id)
  Product(product_id*, product_name, price, inventory_quantity)  PK(product_id)
  Order(order_id*, product_id*, customer_id, order_quantity, order_status)  PK(order_id,product_id)  customer_id->Customer(customer_id); product_id->Product(product_id)
  PickingList(picking_list_id*, order_id, product_id, picking_quantity, picking_status)  PK(picking_list_id)  product_id->Product(product_id)
  DeliveryOrder(delivery_order_id*, order_id, delivery_time, delivery_status)  PK(delivery_order_id)
  Invoice(invoice_id*, order_id, invoice_amount, invoice_date)  PK(invoice_id)
  AccountsReceivableReport(report_id*, order_id, receivable_amount, report_date)  PK(report_id)
```
Differences:
- T Ordered_Product(Order_ID, Ordered_Product_ID, Ordered_Quantity)
- T Picked_Product(Picked_Product_ID, Picked_Product_Quantity, Picking_List_ID)
- R gold rule not enforced: PK Order(order_id)
- R gold rule not enforced: FK PickingList(order_id) -> Order(order_id)
- R gold rule not enforced: FK DeliveryOrder(delivery_order_id) -> Order(order_id)
- R gold rule not enforced: FK Invoice(order_id) -> Order(order_id)
- R gold rule not enforced: FK AccountsReceivableReport(order_id) -> Order(order_id)

## 80. 67552f0a13602ec03b41a9d1

This is a Social Media System. For user management, the system maintains users' basic information (user ID, username, password, etc.), records users' personal information (name, gender, age, etc.), and manages users' personalized information (occupation, interests, personal profile). For post management, the system supports users to publish posts, each post contains a title, description and images, and has a unique ID. For comment management, the system supports users to comment on posts, records the comment time and content, and supports viewing all comments on a post.


Gold schema:
```
  User(Age, Gender, Interests, Name, Occupation, Password, Personal_profile, User_ID*, Username)  PK(User_ID)
  Post(Description, Post_ID*, Title)  PK(Post_ID)
  Image(Image_ID*, Image_URL, Post_ID)  PK(Image_ID)  Post_ID->Post(Post_ID)
  User_post_comment(Comment_content, Comment_time*, Post_ID*, User_ID*)  PK(User_ID,Post_ID,Comment_time)  Post_ID->Post(Post_ID); User_ID->User(User_ID)
```
Generated schema:
```
  users(user_id*, username, password, name, gender, age, occupation, interests, personal_profile)  PK(user_id)
  posts(post_id*, user_id, title, description, images)  PK(post_id)  user_id->users(user_id)
  comments(post_id*, user_id*, comment_time*, content)  PK(post_id,user_id,comment_time)  post_id->posts(post_id); user_id->users(user_id)
```
Differences:
- T Image(Image_ID, Image_URL, Post_ID)

## 81. 67552f0a13602ec03b41a7de

A construction installation company has multiple suppliers, each of which has a Supplier ID, name, telephone, email, and address. The company undertakes multiple installation projects, each requiring the procurement of materials from suppliers. The procurement records must include Project ID, Supplier ID, purchase date, material name, material quantity, unit price of the material, and total price. The Supplier Management Information System shall be capable of managing procurement records and assessing supplier credibility.


Gold schema:
```
  Supplier(Address, Email, Name, Supplier_ID*, Telephone)  PK(Supplier_ID)
  Project(Actual_Completion_Date, Expected_Completion_Date, Project_Budget, Project_ID*, Project_Location, Project_Name, Start_Date)  PK(Project_ID)
  Material(Material_Description, Material_ID*, Material_Name)  PK(Material_ID)
  Supplier_Credit_Assessment(Assessment_Content, Assessment_Date, Assessment_ID*, Assessment_Score, Supplier_ID)  PK(Assessment_ID)  Supplier_ID->Supplier(Supplier_ID)
  Procurement_Record(Material_ID, Material_Quantity, Material_Unit_Price, Procurement_Record_ID*, Project_ID, Purchase_Date, Supplier_ID, Total_Price)  PK(Procurement_Record_ID)  Project_ID->Project(Project_ID); Supplier_ID->Supplier(Supplier_ID)
```
Generated schema:
```
  Supplier(supplier_id*, name, telephone, email, address)  PK(supplier_id)
  Project(project_id*)  PK(project_id)
  Procurement(project_id*, supplier_id*, purchase_date*, material_name*, material_quantity, unit_price, total_price)  PK(project_id,supplier_id,purchase_date,material_name)  project_id->Project(project_id); supplier_id->Supplier(supplier_id)
```
Differences:
- T Material(Material_Description, Material_ID, Material_Name)
- T Supplier_Credit_Assessment(Assessment_Content, Assessment_Date, Assessment_ID, Assessment_Score, Supplier_ID)
- C Project.Actual_Completion_Date
- C Project.Expected_Completion_Date
- C Project.Project_Budget
- C Project.Project_Location
- C Project.Project_Name
- C Project.Start_Date
- C Procurement_Record.Procurement_Record_ID
- R rule gold forbids: PK Procurement(project_id,supplier_id,purchase_date,material_name)

## 82. 67552f0b13602ec03b41aaab

The Library Management System tracks information related to borrowers and books, as well as the management of borrowing transactions and penalties for overdue returns. The main functional requirements of the system include:
1.Borrower: Each borrower must have their borrowing-related information recorded, including Name, Overdue Books, and Fines.
2.Books: Records detailed information about each book, such as Book Title, Author, Publication Date, Publisher, Stock, Loan Status, Loan Duration, and Fine.
3.Borrower Loaned Books: When a borrower checks out a book, the system should record the Loan Date and the Expected Return Date.
4.Fines: If a borrower returns a book late, a fine should be recorded, which includes the Fine Amount and Overdue Days.

Gold schema:
```
  Borrower(Borrower_ID*, Fines, Name, Overdue_Books)  PK(Borrower_ID)
  Book(Author, Book_ID*, Book_Title, Fine, Loan_Duration, Loan_Status, Publication_Date, Publisher, Stock)  PK(Book_ID)
  Borrower_Loaned_Books(Book_ID*, Borrower_ID*, Expected_Return_Date, Loan_Date)  PK(Borrower_ID,Book_ID)  Book_ID->Book(Book_ID); Borrower_ID->Borrower(Borrower_ID)
  Fines(Book_ID*, Borrower_ID*, Fine_Amount, Overdue_Days)  PK(Borrower_ID,Book_ID)  Book_ID->Book(Book_ID); Borrower_ID->Borrower(Borrower_ID)
```
Generated schema:
```
  Borrower(borrower_id*, name, overdue_books, fines)  PK(borrower_id)
  Book(book_id*, title, author, publication_date, publisher, stock, loan_status, loan_duration, fine)  PK(book_id)
  Loan(borrower_id*, book_id*, loan_date*, expected_return_date)  PK(borrower_id,book_id,loan_date)  borrower_id->Borrower(borrower_id); book_id->Book(book_id)
  Fine(borrower_id*, book_id*, loan_date*, fine_amount, overdue_days)  PK(borrower_id,book_id,loan_date)  borrower_id->Borrower(borrower_id); book_id->Book(book_id); borrower_id,book_id,loan_date->Loan(borrower_id,book_id,loan_date)
```
Differences:
- R gold rule not enforced: PK Loan(borrower_id,book_id)
- R gold rule not enforced: PK Fine(borrower_id,book_id)
- R rule gold forbids: PK Loan(borrower_id,book_id,loan_date)

## 83. 67552f0a13602ec03b41a979

Business requirements description for an airline reservation system:
The system manages multiple customers, with customer information including name, contact information, and credit card number. The system cooperates with multiple airlines, each having an ID, name, and contact information. Each airline operates multiple flights, with flight information including flight number, destination, departure time, arrival time, and the associated airline. Customers can make flight reservations, with reservation information including reservation number, reservation date, reservation time, and number of tickets. Each reservation corresponds to a payment record, which includes payment record ID, payment amount, payment date, and payment method.

Gold schema:
```
  Customer(Contact_Information, Credit_Card_Number, Customer_ID*, Name)  PK(Customer_ID)
  Airline(Airline_ID*, Contact_Information, Name)  PK(Airline_ID)
  Flight(Airline_ID, Arrival_Time, Departure_Time, Destination, Flight_ID*, Flight_Number)  PK(Flight_ID)  Airline_ID->Airline(Airline_ID)
  Reservation(Customer_ID, Flight_ID, Number_of_Tickets, Reservation_Date, Reservation_ID*, Reservation_Time)  PK(Reservation_ID)  Customer_ID->Customer(Customer_ID); Flight_ID->Flight(Flight_ID)
  Payment_Record(Payment_Amount, Payment_Date, Payment_ID*, Payment_Method, Reservation_ID)  PK(Payment_ID)  Reservation_ID->Reservation(Reservation_ID)
```
Generated schema:
```
  Customer(customer_id*, name, contact_info, credit_card_number)  PK(customer_id)
  Airline(airline_id*, name, contact_info)  PK(airline_id)
  Flight(flight_number*, destination, departure_time, arrival_time, airline_id*)  PK(flight_number,airline_id)  airline_id->Airline(airline_id)
  Reservation(reservation_number*, customer_id, flight_number, reservation_date, reservation_time, num_tickets)  PK(reservation_number)  customer_id->Customer(customer_id)
  Payment(payment_record_id*, reservation_number, amount, payment_date, payment_method)  PK(payment_record_id)  reservation_number->Reservation(reservation_number)
```
Differences:
- C Flight.Flight_Number
- R gold rule not enforced: PK Flight(flight_number)
- R gold rule not enforced: FK Reservation(flight_number) -> Flight(flight_number)

## 84. 67552f0a13602ec03b41a7cf

The Electronic Device Repair Service Center provides repair services for electronic devices such as mobile phones and computers. The service center has multiple repair workstations, with multiple repair technicians at each workstation. Each repair task includes a Task ID, Customer Information (Customer Name, Customer Phone Number), Product Information (Product Name, Model Number, Fault Description), Repair Date, Repair Type, and Repair Duration. After completion of repairs, the system must record Repair Cost, Repair Results, and Customer Feedback. Repair technician performance evaluation is based on the number of completed repair tasks and customer satisfaction ratings.

Gold schema:
```
  Workstation(Workstation_ID*, Workstation_Name)  PK(Workstation_ID)
  Product(Product_ID*, Product_Model, Product_Name)  PK(Product_ID)
  Repair_Technician(Repair_Technician_ID*, Repair_Technician_Name, Repair_Technician_Phone, Workstation_ID)  PK(Repair_Technician_ID)  Workstation_ID->Workstation(Workstation_ID)
  Repair_Record(Customer_Feedback, Customer_Name, Customer_Phone, Fault_Description, Product_ID*, Repair_Duration, Repair_Technician_ID*, Repair_Time*, Repair_Type)  PK(Repair_Technician_ID,Product_ID,Repair_Time)  Product_ID->Product(Product_ID); Repair_Technician_ID->Repair_Technician(Repair_Technician_ID)
```
Generated schema:
```
  Workstation(workstation_id*)  PK(workstation_id)
  Technician(technician_id*, workstation_id, name)  PK(technician_id)  workstation_id->Workstation(workstation_id)
  RepairTask(task_id*, customer_name, customer_phone, product_name, model_number, fault_description, repair_date, repair_type, repair_duration, repair_cost, repair_result, customer_feedback, technician_id)  PK(task_id)  technician_id->Technician(technician_id)
```
Differences:
- T Product(Product_ID, Product_Model, Product_Name)
- C Workstation.Workstation_Name
- C Repair_Technician.Repair_Technician_Phone
- R gold rule not enforced: PK RepairTask(technician_id,product_name,repair_date)

## 85. 67552f0a13602ec03b41a8ac

Below is the database business requirements analysis for the Mexican tortilla production and sales system: The system manages the production and sales of Mexican tortillas, as well as user permission management, involving multiple entities and relationships. First are the ingredients (Ingredient ID, Ingredient Name, Ingredient Type); the system records all detailed information about the ingredients. Next are the Mexican tortilla design records (Mexican Tortilla ID, Mexican Tortilla Name, Creation Time); the system manages the basic design and creation information of the Mexican tortillas.
Furthermore, the system has users, recording all user information on the platform, including Username, Password, and Account Activation Status. Permissions are used to manage user permission information, defining the available permissions within the system and their descriptions.


Gold schema:
```
  Ingredient(Ingredient_ID*, Ingredient_Name, Ingredient_Type)  PK(Ingredient_ID)
  Mexican_Tortilla_Design(Creation_Time, Mexican_Tortilla_ID*, Mexican_Tortilla_Name)  PK(Mexican_Tortilla_ID)
  User(User_Activation_Status, User_Password, Username*)  PK(Username)
  Permission(Permission_Description, Permission_Name*)  PK(Permission_Name)
  Mexican_Tortilla_Ingredient(Ingredient_ID*, Mexican_Tortilla_ID*)  PK(Mexican_Tortilla_ID,Ingredient_ID)  Ingredient_ID->Ingredient(Ingredient_ID); Mexican_Tortilla_ID->Mexican_Tortilla_Design(Mexican_Tortilla_ID)
  Order(Credit_Card_Expiry_Date, Credit_Card_Number, Credit_Card_Security_Code, Mexican_Tortilla_ID*, Order_Creation_Time*, Recipient*, Recipient_City, Recipient_Postal_Code, Recipient_State_Province, Recipient_Street_Address)  PK(Mexican_Tortilla_ID,Order_Creation_Time,Recipient)  Mexican_Tortilla_ID->Mexican_Tortilla_Design(Mexican_Tortilla_ID); Recipient->User(Username)
  User_Permission(Grant_Time, Permission_Name*, Username*, Validity_Period)  PK(Username,Permission_Name)  Permission_Name->Permission(Permission_Name); Username->User(Username)
```
Generated schema:
```
  Ingredient(ingredient_id*, ingredient_name, ingredient_type)  PK(ingredient_id)
  MexicanTortilla(mexican_tortilla_id*, mexican_tortilla_name, creation_time)  PK(mexican_tortilla_id)
  User(username*, password, account_activation_status)  PK(username)
  Permission(permission_id*, permission_name, description)  PK(permission_id)
```
Differences:
- T Mexican_Tortilla_Ingredient(Ingredient_ID, Mexican_Tortilla_ID)
- T Order(Credit_Card_Expiry_Date, Credit_Card_Number, Credit_Card_Security_Code, Mexican_Tortilla_ID, Order_Creation_Time, Recipient, Recipient_City, Recipient_Postal_Code, Recipient_State_Province, Recipient_Street_Address)
- T User_Permission(Grant_Time, Permission_Name, Username, Validity_Period)
- R gold rule not enforced: PK Permission(permission_name)

## 86. 67552f0b13602ec03b41aa68

The university's digitized archive management system shall store and manage basic information such as student records, faculty and staff records, and research project records. It shall provide users with flexible search and query functions while meeting the requirements for security and stability in terms of access control, operation auditing, and data backup. The system shall record information such as name, major, and grades in student records, and store personal information, job title, and work history of teachers in faculty and staff records. For research projects, the system shall record information such as project name, principal investigator, funding, and research outcomes. Users shall be granted different system access permissions based on their roles, and the system shall perform granular management of these permissions and retain user operation logs for auditing purposes. To ensure the security of records, the system shall perform regular backups and support incremental or differential backup mechanisms for rapid recovery in case of failures.

Gold schema:
```
  User(Account*, Password, Role)  PK(Account)
  Student(Average_Grade, Major, Name, Student_ID*)  PK(Student_ID)
  Teacher(Age, Contact_Information, Gender, Job_Title, Name, Teacher_ID*, Work_History)  PK(Teacher_ID)
  Log_Information(Detailed_Description, Operation_Time*, Operation_Type, User_Account*)  PK(User_Account,Operation_Time)  User_Account->User(Account)
  Research_Project(Funding, Outcome, Project_ID*, Project_Name, Responsible_Teacher)  PK(Project_ID)  Responsible_Teacher->Teacher(Teacher_ID)
  Teacher_Responsible_for_Research_Project(Project_ID*, Teacher_ID*)  PK(Project_ID,Teacher_ID)  Project_ID->Research_Project(Project_ID); Teacher_ID->Teacher(Teacher_ID)
```
Generated schema:
```
  students(student_id*, name, major, grades)  PK(student_id)
  faculty_staff(staff_id*, name, job_title, work_history)  PK(staff_id)
  research_projects(project_id*, project_name, principal_investigator, funding, research_outcomes)  PK(project_id)  principal_investigator->faculty_staff(staff_id)
  users(user_id*, role)  PK(user_id)
  permissions(permission_id*, user_id, resource, access_level)  PK(permission_id)  user_id->users(user_id)
  operation_logs(log_id*, user_id, operation_time, action, target_resource)  PK(log_id)  user_id->users(user_id)
  backups(backup_id*, backup_time, backup_type, status)  PK(backup_id)
```
Differences:
- C User.Password
- C Teacher.Age
- C Teacher.Contact_Information
- C Teacher.Gender
- C Log_Information.Detailed_Description
- C Log_Information.Operation_Type
- R gold rule not enforced: PK operation_logs(user_id,operation_time)
- R gold rule not enforced: FK permissions(permission_id) -> research_projects(project_id)
- R gold rule not enforced: FK permissions(user_id) -> faculty_staff(staff_id)
- R rule gold forbids: PK permissions(permission_id)
- R rule gold forbids: FK permissions(user_id) -> users(user_id)

## 87. 67552f0a13602ec03b41a9f1

System Requirements Function Description

According to the provided file content, Weishu is a novel reading system based on WeChat applet, and the main functional modules are as follows:

1: My bookshelf: Users can add their favorite novels to the bookshelf for subsequent reading.

2: Bookstore: Provides browsing and search functions for various novels, and users can find their favorite novels.

3: Personal Center: Users can view and manage personal information, such as changing passwords, viewing bookshelves, etc.

4: H5 reader: Provides online reading function and supports reading novel content directly in WeChat applet.

5: Login and registration: Users can manage their accounts through registration and login functions.

6: Book reviews: Users can comment on novels and share their reading experience.

7: Book rankings: Display popular novel rankings to help users discover popular books.

Gold schema:
```
  User(Creation_time, Email, Password, Update_time, User_ID*, Username)  PK(User_ID)
  Novel(Author, Creation_time, ISBN, Novel_ID*, Novel_description, Novel_title, Publication_date, Update_time)  PK(Novel_ID)
  Bookshelf(Add_time, Bookshelf_ID*, Novel_ID, User_ID)  PK(Bookshelf_ID)  Novel_ID->Novel(Novel_ID); User_ID->User(User_ID)
  Book_review(Book_review_ID*, Creation_time, Novel_ID, Rating, Review_content, User_ID)  PK(Book_review_ID)  Novel_ID->Novel(Novel_ID); User_ID->User(User_ID)
  Novel_added_to_Bookshelf(Add_time*, Bookshelf_ID*, Novel_ID*)  PK(Novel_ID,Bookshelf_ID,Add_time)  Bookshelf_ID->Bookshelf(Bookshelf_ID); Novel_ID->Novel(Novel_ID)
```
Generated schema:
```
  users(user_id*, username, password, registration_date)  PK(user_id)
  novels(novel_id*, title, author, description, category, popularity_score)  PK(novel_id)
  bookshelves(user_id*, novel_id*, added_date)  PK(user_id,novel_id)  user_id->users(user_id); novel_id->novels(novel_id)
  reviews(user_id*, novel_id*, review_time*, content)  PK(user_id,novel_id,review_time)  user_id->users(user_id); novel_id->novels(novel_id)
  rankings(rank_date*, novel_id*, rank_position)  PK(rank_date,novel_id)  novel_id->novels(novel_id)
```
Differences:
- T Novel_added_to_Bookshelf(Add_time, Bookshelf_ID, Novel_ID)
- C User.Creation_time
- C User.Email
- C User.Update_time
- C Novel.Creation_time
- C Novel.ISBN
- C Novel.Publication_date
- C Novel.Update_time
- C Bookshelf.Bookshelf_ID
- C Book_review.Book_review_ID
- C Book_review.Rating
- R rule gold forbids: PK bookshelves(user_id,novel_id)
- R rule gold forbids: PK reviews(user_id,novel_id,review_time)

## 88. 67552f0b13602ec03b41aa53

This is a Tower Base Station Monitoring Management System. For signal acquisition management, the system collects operational data through various sensors installed at the tower top, including displacement sensors, wind speed and direction sensors, acceleration sensors, and tilt sensors, used to collect tower head displacement, wind speed, acceleration, and other data. Each sensor has its basic information such as ID, type, installation location, and collection frequency. The collected data is transmitted to the backend through LoRa or 4G after microcontroller authentication processing. For data analysis management, the system establishes a theoretical displacement model for communication towers based on national regulations, compares and analyzes the measured data from each monitoring point with the theoretical model, calculates parameters such as wind speed displacement, and automatically generates alarm information when measured displacement exceeds theoretical values. All monitoring data is stored on the server and generates statistical graphs such as displacement curves and wind speed statistical curves. For environmental monitoring management, the system monitors the environmental conditions within the base station micro-network through HDC1080 temperature and humidity sensors, which feature low power consumption and high accuracy, capable of simultaneously monitoring temperature and humidity data. The system automatically issues alarm signals when environmental indicators are abnormal. For early warning and alarm management, the system displays tower working status in text or graphical form, shows the operation status of each base station on maps through B/S network combined with GIS, uses different markers to identify abnormal conditions, promptly pushes fault information to maintenance personnel, and records the processing. Maintenance personnel have employee ID, name, contact information, and responsible area.

Gold schema:
```
  Base_station(Geographic_location, ID*, Operating_status)  PK(ID)
  Maintenance_personnel(Contact_information, Employee_ID*, Name, Responsible_area)  PK(Employee_ID)
  Sensor(Base_station_ID, Collection_frequency, ID*, Installation_location, Type)  PK(ID)  Base_station_ID->Base_station(ID)
  Alarm_information(Alarm_content, Alarm_time, Alarm_type, Base_station_ID, ID*, Processing_status)  PK(ID)  Base_station_ID->Base_station(ID)
  Monitoring_data(Collection_time, Data_type, Data_value, ID*, Sensor_ID)  PK(ID)  Sensor_ID->Sensor(ID)
  Alarm_information_processing(Alarm_information_ID*, Maintenance_personnel_ID*, Processing_method, Processing_result, Processing_time)  PK(Maintenance_personnel_ID,Alarm_information_ID)  Alarm_information_ID->Alarm_information(ID); Maintenance_personnel_ID->Maintenance_personnel(Employee_ID)
```
Generated schema:
```
  sensor(sensor_id*, sensor_type, installation_location, collection_frequency)  PK(sensor_id)
  tower_head_data(sensor_id*, record_time*, displacement, wind_speed, wind_direction, acceleration, tilt)  PK(sensor_id,record_time)  sensor_id->sensor(sensor_id)
  theoretical_model(tower_id*, model_parameters, max_displacement_threshold)  PK(tower_id)
  environmental_data(sensor_id*, record_time*, temperature, humidity)  PK(sensor_id,record_time)  sensor_id->sensor(sensor_id)
  alarm(alarm_id*, alarm_time, alarm_type, location, description, is_resolved)  PK(alarm_id)
  maintenance_personnel(employee_id*, name, contact_info, responsible_area)  PK(employee_id)
  alarm_processing(alarm_id*, employee_id*, process_time*, processing_record)  PK(alarm_id,employee_id,process_time)  alarm_id->alarm(alarm_id); employee_id->maintenance_personnel(employee_id)
```
Differences:
- T Base_station(Geographic_location, ID, Operating_status)
- C Sensor.Base_station_ID
- C Alarm_information.Alarm_content
- C Alarm_information.Base_station_ID
- C Alarm_information.Processing_status
- C Monitoring_data.Data_type
- C Monitoring_data.Data_value
- C Alarm_information_processing.Processing_result
- R gold rule not enforced: PK environmental_data(humidity)
- R gold rule not enforced: PK alarm_processing(employee_id,alarm_id)
- R rule gold forbids: PK environmental_data(sensor_id,record_time)
- R rule gold forbids: PK alarm_processing(alarm_id,employee_id,process_time)

## 89. 67552f0a13602ec03b41a93a

The data management system of a social platform is as follows: the platform contains multiple users. User information includes User Name, Name, Email, Personal Bio, Relationship Status, Phone Number, Creation Time, and Last Edit Time, where User Name is the Primary key and cannot be null. Post information includes Post ID, Post Content, Post Title, User Name, Creation Time, and Last Edit Time. Comment information includes Comment ID, Post ID, User Name, Comment Content, Creation Time, and Last Edit Time, where Comment ID is the Primary key and auto-incremented, Post ID is a Foreign key referencing the Post ID field in the post table, and User Name is a Foreign key referencing the User Name field in the user table. These tables ensure efficient management of platform data and seamless user interactions.

Gold schema:
```
  User(Creation_Time, Email, Last_Edit_Time, Name, Personal_Bio, Phone_Number, Relationship_Status, User_ID*)  PK(User_ID)
  Post(Creation_Time, Last_Edit_Time, Post_Content, Post_ID*, Post_Title, User_ID)  PK(Post_ID)  User_ID->User(User_ID)
  Comment(Comment_Content, Creation_Time, Last_Edit_Time*, Post_ID*, User_ID*)  PK(User_ID,Post_ID,Last_Edit_Time)  Post_ID->Post(Post_ID); User_ID->User(User_ID)
```
Generated schema:
```
  user(user_name*, name, email, personal_bio, relationship_status, phone_number, creation_time, last_edit_time)  PK(user_name)
  post(post_id*, post_content, post_title, user_name, creation_time, last_edit_time)  PK(post_id)  user_name->user(user_name)
  comment(comment_id*, post_id, user_name, comment_content, creation_time, last_edit_time)  PK(comment_id)  post_id->post(post_id); user_name->user(user_name)
```
Differences:
- R gold rule not enforced: PK comment(user_name,post_id,last_edit_time)

## 90. 67552f0b13602ec03b41aa30

The Yuci Bus Dispatch System aims to optimize bus operations and management and improve passenger experience. The main functions of the system are as follows:
1. Route management: manage bus route information, including route number, starting point, end point, passing stations, etc.
2. Vehicle management: manage bus information, including vehicle number, vehicle type, vehicle status, etc.
3. Allocation and dispatch: arrange drivers to drive specific vehicles at specified times and along specific routes according to passenger flow and actual needs.
4. Employee management: manage bus system employee information, including employee number, name, ID number, position, contact information, etc. The system supports automatic addition of employee information through Baidu's ID card recognition interface.
5. Announcement management: publish and manage announcement information of the bus system, including announcement title, content, release time, etc.
6. Passenger user management: manage passenger information, including user number, name, contact information, registration information, etc. Support passenger registration, login, query bus routes, view announcements, register for rides, etc.
7. Mobile terminal function: Provide an APP based on web page encapsulation, through which passengers can query bus routes, view announcements, register and log in, register for rides, etc.
8. Statistics function: The background provides a time-sharing statistics view of bus trips and passenger flow, and uses the Echart plug-in to realize data visualization.

Gold schema:
```
  Bus_Route(Destination, Passing_Stations, Route_ID*, Starting_Point)  PK(Route_ID)
  Bus(Vehicle_ID*, Vehicle_Status, Vehicle_Type)  PK(Vehicle_ID)
  Employee(Contact_Information, Employee_ID*, ID_Number, Name, Position)  PK(Employee_ID)
  Announcement(Announcement_Content, Announcement_ID*, Announcement_Title, Release_Time)  PK(Announcement_ID)
  Passenger(Contact_Information, Name, Registration_Information, User_ID*)  PK(User_ID)
  Dispatch_Route_Arrangement(Dispatch_Task_ID*, Route_ID)  PK(Dispatch_Task_ID)  Route_ID->Bus_Route(Route_ID)
  Dispatch_Vehicle_Arrangement(Dispatch_Task_ID*, Vehicle_ID)  PK(Dispatch_Task_ID)  Vehicle_ID->Bus(Vehicle_ID)
  Dispatch_Employee_Arrangement(Dispatch_Task_ID*, Employee_ID)  PK(Dispatch_Task_ID)  Employee_ID->Employee(Employee_ID)
```
Generated schema:
```
  Route(route_number*, start_point, end_point, passing_stations)  PK(route_number)
  Vehicle(vehicle_number*, vehicle_type, vehicle_status)  PK(vehicle_number)
  Employee(employee_number*, name, id_number, position, contact_info)  PK(employee_number)
  Dispatch(employee_number*, vehicle_number*, route_number*, dispatch_time*)  PK(employee_number,vehicle_number,route_number,dispatch_time)  employee_number->Employee(employee_number); vehicle_number->Vehicle(vehicle_number); route_number->Route(route_number)
  Announcement(announcement_id*, title, content, release_time)  PK(announcement_id)
  Passenger(user_number*, name, contact_info, registration_info)  PK(user_number)
  RideRegistration(user_number*, route_number*, registration_time*)  PK(user_number,route_number,registration_time)  user_number->Passenger(user_number); route_number->Route(route_number)
```
Differences:
- T Dispatch_Route_Arrangement(Dispatch_Task_ID, Route_ID)
- T Dispatch_Vehicle_Arrangement(Dispatch_Task_ID, Vehicle_ID)
- C Bus_Route.Destination
- R gold rule not enforced: PK Dispatch(dispatch_time)

## 91. 67552f0a13602ec03b41a97c

The requirements analysis of a certain enterprise management system is as follows:
1. Employee management: including employee information, job assignment, performance appraisal, salary number, creation time, update time, etc. An employee can participate in multiple projects.
2. Supplier management: including supplier information, supplier relationship management, creation time, update time, etc. A supplier can supply multiple projects.
3. Project management: including project information, project progress management, creation time, update time, etc. A project contains multiple employees and can have multiple suppliers.
4. Attendance management: including employee number, employee clock-in, attendance record, creation time, update time, etc.
5. Salary management: including salary payment, salary calculation, creation time, update time, etc.

Gold schema:
```
  Supplier_Table(Creation_Time, Supplier_ID*, Supplier_Information, Supplier_Relationship_Management, Update_Time)  PK(Supplier_ID)
  Project_Table(Creation_Time, Project_ID*, Project_Information, Project_Progress_Management, Update_Time)  PK(Project_ID)
  Salary_Table(Creation_Time, Salary_Calculation, Salary_Distribution, Salary_ID*, Update_Time)  PK(Salary_ID)
  Supplier_Supply_Project(Project_ID*, Supplier_ID*)  PK(Supplier_ID,Project_ID)  Project_ID->Project_Table(Project_ID); Supplier_ID->Supplier_Table(Supplier_ID)
  Employee_Table(Creation_Time, Employee_ID*, Employee_Information, Performance_Evaluation, Position_Allocation, Salary_ID, Update_Time)  PK(Employee_ID)  Salary_ID->Salary_Table(Salary_ID)
  Attendance_Record_Table(Attendance_ID*, Attendance_Record, Creation_Time, Employee_ID, Employee_Punch_In, Update_Time)  PK(Attendance_ID)  Employee_ID->Employee_Table(Employee_ID)
  Employee_Project_Allocation(Employee_ID*, Project_ID*)  PK(Employee_ID,Project_ID)  Employee_ID->Employee_Table(Employee_ID); Project_ID->Project_Table(Project_ID)
```
Generated schema:
```
  employee(employee_number*, name, job_assignment, performance_appraisal, salary_number, creation_time, update_time)  PK(employee_number)
  supplier(supplier_number*, name, relationship_info, creation_time, update_time)  PK(supplier_number)
  project(project_number*, name, progress, creation_time, update_time)  PK(project_number)
  employee_project(employee_number*, project_number*)  PK(employee_number,project_number)  employee_number->employee(employee_number); project_number->project(project_number)
  supplier_project(supplier_number*, project_number*)  PK(supplier_number,project_number)  supplier_number->supplier(supplier_number); project_number->project(project_number)
  attendance(employee_number*, clock_in_time*, record, creation_time, update_time)  PK(employee_number,clock_in_time)  employee_number->employee(employee_number)
  salary_payment(employee_number*, payment_date*, amount, calculation_details, creation_time, update_time)  PK(employee_number,payment_date)  employee_number->employee(employee_number)
```
Differences:
- C Supplier_Table.Supplier_Information
- C Project_Table.Project_Information
- C Salary_Table.Salary_Distribution
- C Employee_Table.Employee_Information
- C Attendance_Record_Table.Attendance_ID
- C Attendance_Record_Table.Attendance_Record
- C Attendance_Record_Table.Employee_Punch_In
- R gold rule not enforced: PK salary_payment(employee_number)
- R gold rule not enforced: FK employee(salary_number) -> salary_payment(employee_number)
- R rule gold forbids: FK salary_payment(employee_number) -> employee(employee_number)

## 92. 67552f0a13602ec03b41a98e

Hospital Information System

Main functions of the system:
1. Department management: manage hospital department information, including department name, floor, etc.
2. Doctor management: manage doctor information, including doctor number, name, gender, title, etc.
3. Patient management: manage patient information, including patient name, age, gender, etc.
4. Diagnosis management: record the doctor's diagnosis information on the patient
5. Prescription management: record the prescription information issued by the doctor for the patient
6. Drug management: manage drug information, including drug name, price, manufacturer, etc.
7. Drug list management: record the drugs and their quantities included in the prescription

Gold schema:
```
  Department(Department_Name*, Floor)  PK(Department_Name)
  Doctor(Doctor_ID*, Gender, Name, Title)  PK(Doctor_ID)
  Patient(Age, Gender, Patient_Name*)  PK(Patient_Name)
  Medicine(Manufacturer, Medicine_Name*, Price)  PK(Medicine_Name)
  Prescription(Prescription_Information*)  PK(Prescription_Information)
  Diagnosis_Management(Diagnosis_Information, Doctor_ID*, Patient_Name*)  PK(Doctor_ID,Patient_Name)  Doctor_ID->Doctor(Doctor_ID); Patient_Name->Patient(Patient_Name)
  Prescription_Management(Doctor_ID*, Patient_Name*, Prescription_Information)  PK(Doctor_ID,Patient_Name)  Doctor_ID->Doctor(Doctor_ID); Patient_Name->Patient(Patient_Name)
  Medicine_List_Management(Medicine_Name*, Prescription_Information*, Quantity)  PK(Prescription_Information,Medicine_Name)  Medicine_Name->Medicine(Medicine_Name); Prescription_Information->Prescription(Prescription_Information)
```
Generated schema:
```
  Department(department_id*, department_name, floor)  PK(department_id)
  Doctor(doctor_number*, name, gender, title, department_id)  PK(doctor_number)  department_id->Department(department_id)
  Patient(patient_id*, name, age, gender)  PK(patient_id)
  Diagnosis(diagnosis_id*, doctor_number, patient_id, diagnosis_date, diagnosis_content)  PK(diagnosis_id)  doctor_number->Doctor(doctor_number); patient_id->Patient(patient_id)
  Prescription(prescription_id*, doctor_number, patient_id, prescription_date)  PK(prescription_id)  doctor_number->Doctor(doctor_number); patient_id->Patient(patient_id)
  Drug(drug_id*, drug_name, price, manufacturer)  PK(drug_id)
  Drug_List(prescription_id*, drug_id*, quantity)  PK(prescription_id,drug_id)  prescription_id->Prescription(prescription_id); drug_id->Drug(drug_id)
```
Differences:
- T Prescription_Management(Doctor_ID, Patient_Name, Prescription_Information)
- R gold rule not enforced: PK Department(department_name)
- R gold rule not enforced: PK Patient(name)
- R gold rule not enforced: PK Drug(drug_name)
- R gold rule not enforced: PK Diagnosis(doctor_number,patient_id)
- R gold rule not enforced: FK Diagnosis(patient_id) -> Patient(name)
- R gold rule not enforced: FK Drug_List(drug_id) -> Drug(drug_name)
- R rule gold forbids: PK Diagnosis(diagnosis_id)

## 93. 67552f0a13602ec03b41a84c

Here is the English translation in database requirement description style:

The following describes the business requirements for a private wealth management system database: The private wealth management company is responsible for providing asset management services to multiple clients, and financial advisors are responsible for developing investment plans based on clients' needs and risk preferences. The Financial Advisor (Advisor ID, Name, Hire Date, Contact Number) table records the basic information of each advisor for identifying and managing the company's financial advisors. The Client (Client ID, Name, ID Number, Contact Number, Risk Preference, Total Assets) table records detailed information about clients, managing each client's basic situation and financial needs.

The Financial Product (Product Code, Product Name, Product Type, Product Value) table contains various financial products offered by the company, helping manage and display products available for client investment. The Investment Portfolio (Portfolio ID, Client ID, Product Code, Quantity Held) table is used to record the financial products held by each client, ensuring the ability to track clients' investment situations.

The Transaction Record (Record ID, Portfolio ID, Product Code, Transaction Type, Transaction Quantity, Transaction Price, Transaction Time) table records each client transaction to track and manage client trading behavior.

Through the above data tables, the system can comprehensively manage client assets, risk preferences, investment portfolios, and transaction records, assisting financial advisors in developing appropriate wealth management plans for clients.


Gold schema:
```
  Financial_Advisor(Advisor_ID*, Contact_Number, Hire_Date, Name)  PK(Advisor_ID)
  Client(Client_ID*, Contact_Number, ID_Number, Name, Risk_Preference, Total_Assets)  PK(Client_ID)
  Financial_Product(Product_Code*, Product_Name, Product_Type, Product_Value)  PK(Product_Code)
  Client_Inquiry_Advisor(Advisor_ID*, Client_ID*, Inquiry_Content, Inquiry_Time*)  PK(Advisor_ID,Client_ID,Inquiry_Time)  Advisor_ID->Financial_Advisor(Advisor_ID); Client_ID->Client(Client_ID)
  Client_Holds_Financial_Products(Client_ID*, Product_Code*, Quantity_Held)  PK(Client_ID,Product_Code)  Client_ID->Client(Client_ID); Product_Code->Financial_Product(Product_Code)
  Client_Transactions_Products(Client_ID*, Product_Code*, Transaction_Price, Transaction_Quantity, Transaction_Time*, Transaction_Type)  PK(Client_ID,Product_Code,Transaction_Time)  Client_ID->Client(Client_ID); Product_Code->Financial_Product(Product_Code)
```
Generated schema:
```
  Financial_Advisor(advisor_id*, name, hire_date, contact_number)  PK(advisor_id)
  Client(client_id*, name, id_number, contact_number, risk_preference, total_assets)  PK(client_id)
  Financial_Product(product_code*, product_name, product_type, product_value)  PK(product_code)
  Investment_Portfolio(portfolio_id*, client_id, product_code, quantity_held)  PK(portfolio_id)  client_id->Client(client_id); product_code->Financial_Product(product_code)
  Transaction_Record(record_id*, portfolio_id, product_code, transaction_type, transaction_quantity, transaction_price, transaction_time)  PK(record_id)  portfolio_id->Investment_Portfolio(portfolio_id); product_code->Financial_Product(product_code)
```
Differences:
- T Client_Inquiry_Advisor(Advisor_ID, Client_ID, Inquiry_Content, Inquiry_Time)
- R gold rule not enforced: PK Investment_Portfolio(client_id,product_code)
- R gold rule not enforced: FK Transaction_Record(record_id) -> Client(client_id)
- R rule gold forbids: PK Transaction_Record(record_id)

## 94. 67552f0a13602ec03b41a950

This database table is used for a sports league management system. The specific functions are as follows:

1. League management: league information can be added, modified and deleted, including league name, region, parent league and person in charge.

2. Regional association: leagues can be associated with specific regions. When a region is deleted, all leagues under the region will be automatically deleted.

3. League hierarchy: leagues can have hierarchical relationships. For example, top leagues (such as the Bundesliga) can have lower leagues (such as regional leagues).

4. User management: leagues can specify a person in charge, who can be a user in the system.

5. Data tracking: record the creation time and creator of league information, as well as the last modification time and modifier, to facilitate tracking of data change history.

6. Concurrency control: detect concurrency issues through version numbers to ensure data consistency when multiple users modify the same league information at the same time.

This system can be used to manage and maintain information of various sports leagues, support the hierarchical relationship and regional division of leagues, and provide user management and data change history tracking functions.

Gold schema:
```
  user(date_of_birth, gender, last_login_time, name, registration_time, user_ID*, username)  PK(user_ID)
  region(region_ID*, region_name)  PK(region_ID)
  league(league_ID*, league_name, responsible_person_ID)  PK(league_ID)  responsible_person_ID->user(user_ID)
  league_region_association(league_ID*, region_ID*)  PK(league_ID,region_ID)  league_ID->league(league_ID); region_ID->region(region_ID)
  league_hierarchy(lower_league_ID*, upper_league_ID*)  PK(upper_league_ID,lower_league_ID)  lower_league_ID->league(league_ID); upper_league_ID->league(league_ID)
  league_creator(creator_ID*, league_ID*)  PK(league_ID,creator_ID)  creator_ID->user(user_ID); league_ID->league(league_ID)
  league_modifier(league_ID*, modifier_ID*)  PK(league_ID,modifier_ID)  league_ID->league(league_ID); modifier_ID->user(user_ID)
```
Generated schema:
```
  league(league_id*, league_name, region, parent_league_id, person_in_charge_id, created_at, created_by, last_modified_at, last_modified_by, version)  PK(league_id)  parent_league_id->league(league_id); person_in_charge_id->user(user_id); created_by->user(user_id); last_modified_by->user(user_id)
  user(user_id*, user_name)  PK(user_id)
```
Differences:
- T region(region_ID, region_name)
- T league_region_association(league_ID, region_ID)
- T league_hierarchy(lower_league_ID, upper_league_ID)
- T league_creator(creator_ID, league_ID)
- T league_modifier(league_ID, modifier_ID)
- C user.date_of_birth
- C user.gender
- C user.last_login_time
- C user.registration_time
- C user.username

## 95. 67552f0a13602ec03b41a9a8

The blog management system requires the recording of information for both platform users and administrators, and allows users to publish articles, post comments, and reply to comments. The system must be able to distinguish between regular users and administrators, and store the status (such as pending review, reviewed) and publication time for each article, comment, and reply. The system shall support viewing the number of reads and likes on articles, and be capable of tracking which articles, comments, or replies a user has made at what times.

Gold schema:
```
  User(Contact_Information, User_ID*, User_Name, User_Permissions)  PK(User_ID)
  Article(Article_ID*, Number_of_Likes, Number_of_Reads, Publication_Time, Publishing_User, Status)  PK(Article_ID)
  Comment(Comment_ID*, Publication_Time, Publishing_User, Status)  PK(Comment_ID)
```
Generated schema:
```
  users(user_id*, username, is_admin)  PK(user_id)
  articles(article_id*, user_id, title, content, status, publication_time, read_count, like_count)  PK(article_id)  user_id->users(user_id)
  comments(comment_id*, article_id, user_id, content, status, publication_time)  PK(comment_id)  article_id->articles(article_id); user_id->users(user_id)
  replies(reply_id*, comment_id, user_id, content, status, publication_time)  PK(reply_id)  comment_id->comments(comment_id); user_id->users(user_id)
```
Differences:
- C User.Contact_Information
- C User.User_Permissions
- C Article.Publishing_User
- C Comment.Publishing_User

## 96. 67552f0a13602ec03b41a982

The primary function of a school's academic management system is to manage Student, Teacher, Course information, as well as Student course selection status and grade records. The system includes the following functions:

Student Management: Record basic information about students, including Student Name, Gender, Age, and Phone.

Teacher Management: Record basic information about teachers, including Teacher Name, Gender, Title, and Phone.

Course Management: ecord basic information about courses, including Course Credits, Class Hours, Teaching Teacher, Class Location, and Number of Students Enrolled.

Student Course Selection Management : 
Record the course selection status of students, including Selection Time and Grades. Each student can select multiple courses, and each course can have multiple students enrolled.

Gold schema:
```
  Student(Age, Gender, Name, Phone, Student_ID*)  PK(Student_ID)
  Teacher(Gender, Name, Phone, Teacher_ID*, Title)  PK(Teacher_ID)
  Course(Class_Hours, Class_Location, Course_ID*, Credits, Number_of_Students_Enrolled, Teaching_Teacher_ID)  PK(Course_ID)  Teaching_Teacher_ID->Teacher(Teacher_ID)
  Student_Course_Selection(Course_ID*, Grades, Selection_Time*, Student_ID*)  PK(Student_ID,Course_ID,Selection_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)
```
Generated schema:
```
  Student(student_id*, student_name, gender, age, phone)  PK(student_id)
  Teacher(teacher_id*, teacher_name, gender, title, phone)  PK(teacher_id)
  Course(course_id*, credits, class_hours, teaching_teacher_id, class_location, enrolled_count)  PK(course_id)  teaching_teacher_id->Teacher(teacher_id)
  Enrollment(student_id*, course_id*, selection_time, grade)  PK(student_id,course_id)  student_id->Student(student_id); course_id->Course(course_id)
```
Differences:
- R rule gold forbids: PK Enrollment(student_id,course_id)

## 97. 67552f0a13602ec03b41a92a

Business Requirements Description:
This system is designed for managing work items, with the following core functionalities:
Stores the Attributes for each work item, including Attributes name, Attributes value, and link status.
Records the work item’s ID, name, description, creation date, update date, and other relevant information.
Tracks the link status of work items, which can be used to record the current status or related information about the work item.


Gold schema:
```
  Work_Item(creation_Date, description, update_Date, workItem_ID*, workItem_Name)  PK(workItem_ID)
  Work_Item_Attributes(Attributes_ID*, Attributes_Name, Attributes_Value, link_Status, workItem_ID*)  PK(Attributes_ID,workItem_ID)  workItem_ID->Work_Item(workItem_ID)
```
Generated schema:
```
  work_item(work_item_id*, name, description, creation_date, update_date)  PK(work_item_id)
  work_item_attribute(work_item_id*, attribute_name*, attribute_value, link_status)  PK(work_item_id,attribute_name)  work_item_id->work_item(work_item_id)
```
Differences:
- C Work_Item_Attributes.Attributes_ID
- R rule gold forbids: PK work_item_attribute(work_item_id,attribute_name)

## 98. 67552f0a13602ec03b41a81f

A gas company needs to monitor its production processes. Each production process has a process ID, name, start time, end time, and operator ID. Operators have operator ID, name, department, and contact information. Each monitoring record includes recording time, monitoring parameters, production process ID, and operator ID.

Gold schema:
```
  Operator(Contact_information, Department, Name, Operator_ID*)  PK(Operator_ID)
  Production_process(End_time, Name, Operator_ID, Process_ID*, Start_time)  PK(Process_ID)  Operator_ID->Operator(Operator_ID)
  Monitoring_record(Monitoring_parameters, Production_process_ID*, Recording_time*)  PK(Production_process_ID,Recording_time)  Production_process_ID->Production_process(Process_ID)
```
Generated schema:
```
  production_process(process_id*, name, start_time, end_time, operator_id)  PK(process_id)  operator_id->operator(operator_id)
  operator(operator_id*, name, department, contact_info)  PK(operator_id)
  monitoring_record(recording_time*, monitoring_parameters, production_process_id*, operator_id*)  PK(recording_time,production_process_id,operator_id)  production_process_id->production_process(process_id); operator_id->operator(operator_id)
```
Differences:
- R gold rule not enforced: PK monitoring_record(production_process_id,recording_time)

## 99. 67552f0a13602ec03b41a8f0

The data management system of an e-commerce platform is as follows: The platform includes multiple product categories, with category information consisting of category ID, category name, category alias, cover image path, creation time, and update time. User information includes user ID, username, email, password, creation time, and update time. Order information is stored in the order table, including order ID, user ID, delivery address, postal code, order status, total order price, creation time, and update time, where the user ID is a Foreign key referencing the user ID field in the user table. The relationship between orders and products is recorded in the order product table, including order product ID, order ID, product ID, and product quantity, where the order ID is a Foreign key referencing the order ID field in the order table, and the product ID is a Foreign key referencing the product ID field in the product table. Product information includes product ID, product name, product description, product price, category ID, product status, cover image path, creation time, and update time.

Gold schema:
```
  Category(Category_Alias, Category_ID*, Category_Name, Cover_Image_Path, Creation_Time, Update_Time)  PK(Category_ID)
  User(Creation_Time, Email, Name, Password, Update_Time, User_ID*)  PK(User_ID)
  Product(Category_ID, Cover_Image_Path, Creation_Time, Product_Description, Product_ID*, Product_Name, Product_Price, Product_Status, Update_Time)  PK(Product_ID)  Category_ID->Category(Category_ID)
  Order(Creation_Time, Delivery_Address, Order_ID*, Order_Status, Postal_Code, Total_Order_Price, Update_Time, User_ID)  PK(Order_ID)  User_ID->User(User_ID)
  Order_Contains_Product(Order_ID*, Product_ID*, Product_Quantity)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)
```
Generated schema:
```
  category(category_id*, category_name, category_alias, cover_image_path, creation_time, update_time)  PK(category_id)
  user(user_id*, username, email, password, creation_time, update_time)  PK(user_id)
  order(order_id*, user_id, delivery_address, postal_code, order_status, total_order_price, creation_time, update_time)  PK(order_id)  user_id->user(user_id)
  order_product(order_product_id*, order_id, product_id, product_quantity)  PK(order_product_id)  order_id->order(order_id); product_id->product(product_id)
  product(product_id*, product_name, product_description, product_price, category_id, product_status, cover_image_path, creation_time, update_time)  PK(product_id)  category_id->category(category_id)
```
Differences:
- R gold rule not enforced: PK order_product(order_id,product_id)

## 100. 67552f0b13602ec03b41aaa9

The business requirements description of the hotel and flight booking system is as follows:  

The hotel manages multiple customers, each with a customer ID, name, gender, type, ID number, contact information, booking date, check-in time, and check-out time. Customer types are divided into regular customers and VIP customers, with different types of customers enjoying different discount rates.  

The company manages multiple flights, each with a flight name, flight date, airline name, departure location, departure time, destination, and arrival time. Customers can book flight tickets through the system.  

The company records flight booking information, with each booking record including a booking ID, discount rate, and ticket order number. Each booking also needs to record the customer and flight information.  

Additionally, the company manages multiple customer orders, with each order recording the order ID, customer ID, flight number, ticket order number, and discount rate.

Gold schema:
```
  Customer(Customer_Booking_Date, Customer_Check_in_Time, Customer_Check_out_Time, Customer_Contact_Information, Customer_Gender, Customer_ID*, Customer_ID_Number, Customer_Name, Customer_Type)  PK(Customer_ID)
  Flight(Airline_Name, Arrival_Time, Departure_Location, Departure_Time, Destination, Flight_Date, Flight_ID*, Flight_Name)  PK(Flight_ID)
  Flight_Booking_Record(Booked_Flight_ID, Booking_Record_ID*, Customer_ID, Discount_Rate, Ticket_Order_Number)  PK(Booking_Record_ID)  Booked_Flight_ID->Flight(Flight_ID)
  Order(Customer_ID, Discount_Rate, Order_Flight_ID, Order_ID*, Ticket_Order_Number)  PK(Order_ID)  Customer_ID->Customer(Customer_ID); Order_Flight_ID->Flight(Flight_ID)
```
Generated schema:
```
  Customer(customer_id*, name, gender, type, id_number, contact_information, booking_date, check_in_time, check_out_time)  PK(customer_id)
  Flight(flight_name*, flight_date*, airline_name, departure_location, departure_time, destination, arrival_time)  PK(flight_name,flight_date)
  Flight_Booking(booking_id*, discount_rate, ticket_order_number, customer_id, flight_name, flight_date)  PK(booking_id)  customer_id->Customer(customer_id); flight_name,flight_date->Flight(flight_name,flight_date)
  Customer_Order(order_id*, customer_id, flight_number, ticket_order_number, discount_rate)  PK(order_id)  customer_id->Customer(customer_id)
```
Differences:
- C Flight.Flight_ID
- R rule gold forbids: PK Flight(flight_name,flight_date)
- R rule gold forbids: FK Flight_Booking(customer_id) -> Customer(customer_id)
