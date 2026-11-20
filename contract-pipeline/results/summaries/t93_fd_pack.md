# T93 pack: 60 FDs from the tuning split, seed 93

Units in the pool: base, kept 79, base, removed 57, gold, kept 216, gold, removed 53.

## 67552f0a13602ec03b41a8aa#0

In modern enterprises, the management and evaluation of technology solutions is an important part of ensuring that technology investment generates maximum value and promotes business innovation. With the rapid development of information technology, various technology solutions (such as software tools, hardware equipment, cloud services, artificial intelligence systems, etc.) have become key means for enterprises to improve efficiency, reduce costs, and optimize products and services. However, how to effectively manage and evaluate these technology solutions to ensure that they meet business needs and achieve expected results has become a challenge for enterprises.
Therefore, enterprises need a dedicated technology solution management and evaluation system. Management of technology solutions: record and track the selection, implementation and maintenance process of various technology solutions to ensure that they can continue to meet the technology needs of the enterprise.
Evaluation of solutions: evaluate the effectiveness of various technology solutions, evaluate their cost-effectiveness, implementation progress, user feedback, etc.

Schema:
  User(Email, Gender, Name, Phone, User_ID*)  PK(User_ID)
  Technical_solution(Implementation_expected_end_date, Implementation_start_date, Solution_description, Solution_name, Status, Technical_solution_ID*)  PK(Technical_solution_ID)
  Employee(Contact_number, Email, Employee_ID*, Gender, Name)  PK(Employee_ID)
  Technical_solution_feedback(Feedback_content, Feedback_date*, Satisfaction, Technical_solution_ID*, User_ID*, User_suggestion)  PK(User_ID,Technical_solution_ID,Feedback_date)  Technical_solution_ID->Technical_solution(Technical_solution_ID); User_ID->User(User_ID)
  Technical_solution_evaluation(Employee_ID*, Evaluation_content, Evaluation_date*, Evaluation_indicators, Evaluation_results, Technical_solution_ID*)  PK(Technical_solution_ID,Employee_ID,Evaluation_date)  Employee_ID->Employee(Employee_ID); Technical_solution_ID->Technical_solution(Technical_solution_ID)

FD in Technical_solution_feedback: Technical_solution_ID, User_ID -> User_suggestion

Can these two rows both exist?

```
Technical_solution_feedback:
Feedback_content | Feedback_date | Satisfaction | Technical_solution_ID | User_ID | User_suggestion
-----------------+---------------+--------------+-----------------------+---------+----------------
1                | 1             | 1            | 1                     | 1       | 1
2                | 2             | 2            | 1                     | 1       | 2
```

## 67552f0a13602ec03b41aa04#1

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

FD in properties: owner_id -> created_at

Can these two rows both exist?

```
properties:
property_id | property_title | description | location | area | rent | images | status | created_at | updated_at | owner_id
------------+----------------+-------------+----------+------+------+--------+--------+------------+------------+---------
1           | 1              | 1           | 1        | 1    | 1    | 1      | 1      | 1          | 1          | 1
2           | 2              | 2           | 2        | 2    | 2    | 2      | 2      | 2          | 2          | 1
```

## 67552f0a13602ec03b41a878#2

Supply Chain Management System
The main function of the supply chain management system is to manage procurement, material supply, and production processes between suppliers and companies. The system supports the input of supplier and company information, material management, procurement application handling, and records detailed data for each material production. The specific business description is as follows:

Supplier Management:
The system can manage the basic information of multiple suppliers, including supplier name, address, phone number, fax number, tax ID, etc. Each supplier is categorized based on the region and country they are located in, ensuring that the supplier’s geographical and business background is clearly identified.
The system also records information about the materials produced by suppliers, including material type, production time, production quantity, etc., helping the company understand the production capacity and material supply situation of each supplier.

Company Management:
The system supports recording company information, including company name, address, phone number, email, tax ID, ERP system identifier, etc. The management of company information ensures that procurement and supply chain operations are carried out according to company standards and supports management of companies in different regions and countries.
The company can also manage procurement applications through the system, ensuring that the types, quantities, and delivery times of requested materials meet the company’s production planning needs.

Material Management:
The system can manage basic information about all materials, including material type, name, description, unit, etc. The management of material information helps the company clearly understand the specifications, usage, and inventory levels of each material.
The relationships between materials and suppliers will also be established in the system to track materials produced by different suppliers and their production quantities.

Procurement Application Management:
The system can record internal procurement applications within the company, including material ID, application time, application quantity, remarks, etc., ensuring the rationality of each material request and enabling effective tracking of the procurement process.
The procurement application form is linked with material information, allowing timely adjustments in procurement when demand increases or production plans change, ensuring that production does not halt due to material shortages.

Region and Country Management:
The system supports management of different regions and countries, including region names and country codes and names. Through this information, the system can manage the distribution of suppliers, companies, and materials based on geographical location, improving the optimization ability of the supply chain.
In summary, this supply chain management system helps the company manage the entire procurement and material supply process by recording data on suppliers, materials, procurement applications, and more, optimizing supply chain operations and ensuring that each material procurement and production process is efficient and traceable.

Schema:
  Material(Description, Material_ID*, Name, Type, Unit)  PK(Material_ID)
  Region(Region_ID*, Region_Name)  PK(Region_ID)
  Country(Country_Code, Country_ID*, Country_Name)  PK(Country_ID)
  Procurement_Application(Application_Quantity, Application_Time, Material_ID, Procurement_Application_ID*, Remarks)  PK(Procurement_Application_ID)  Material_ID->Material(Material_ID)
  Supplier(Address, Country_ID, Fax, Name, Phone, Region_ID, Supplier_ID*, Tax_ID)  PK(Supplier_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Company(Activation_Time, Address, Company_ID*, Country_ID, Creation_Time, ERP_System_Identifier, Email, Name, Password, Phone, Region_ID, Security_Answer, Security_Question, Status, Tax_ID, Update_Time, Username, VAT_Registration_Number)  PK(Company_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Supplier_Production_Material(Material_ID*, Production_Quantity, Production_Time*, Remarks, Supplier_ID*)  PK(Material_ID,Supplier_ID,Production_Time)  Material_ID->Material(Material_ID); Supplier_ID->Supplier(Supplier_ID)

FD in Company: Tax_ID -> Name

Can these two rows both exist?

```
Company:
Activation_Time | Address | Company_ID | Country_ID | Creation_Time | ERP_System_Identifier | Email | Name | Password | Phone | Region_ID | Security_Answer | Security_Question | Status | Tax_ID | Update_Time | Username | VAT_Registration_Number
----------------+---------+------------+------------+---------------+-----------------------+-------+------+----------+-------+-----------+-----------------+-------------------+--------+--------+-------------+----------+------------------------
1               | 1       | 1          | 1          | 1             | 1                     | 1     | 1    | 1        | 1     | 1         | 1               | 1                 | 1      | 1      | 1           | 1        | 1
2               | 2       | 2          | 2          | 2             | 2                     | 2     | 2    | 2        | 2     | 2         | 2               | 2                 | 2      | 1      | 2           | 2        | 2
```

## 67552f0b13602ec03b41aa5a#3

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(user_id*, username, password, phone_number, associated_unit, role)  PK(user_id)
  FinancialDocument(document_id*, document_title, document_number, issuing_unit, issue_date, document_category, document_level, validity_status, remarks, document_content, attachment_path)  PK(document_id)
  DocumentOperation(document_id*, operator_id*, operation_time*, operation_type)  PK(document_id,operator_id,operation_time)  document_id->FinancialDocument(document_id); operator_id->User(user_id)
  Notification(notification_id*, publisher_id, notification_content, issue_date, notification_status)  PK(notification_id)  publisher_id->User(user_id)
  SystemConfiguration(config_id*, system_name, database_directory, data_type, file_upload_directory)  PK(config_id)

FD in User: phone_number -> password

Can these two rows both exist?

```
User:
user_id | username | password | phone_number | associated_unit | role
--------+----------+----------+--------------+-----------------+-----
1       | 1        | 1        | 1            | 1               | 1
2       | 2        | 2        | 1            | 2               | 2
```

## 67552f0b13602ec03b41aa5a#4

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(user_id*, username, password, phone_number, associated_unit, role)  PK(user_id)
  FinancialDocument(document_id*, document_title, document_number, issuing_unit, issue_date, document_category, document_level, validity_status, remarks, document_content, attachment_path)  PK(document_id)
  DocumentOperation(document_id*, operator_id*, operation_time*, operation_type)  PK(document_id,operator_id,operation_time)  document_id->FinancialDocument(document_id); operator_id->User(user_id)
  Notification(notification_id*, publisher_id, notification_content, issue_date, notification_status)  PK(notification_id)  publisher_id->User(user_id)
  SystemConfiguration(config_id*, system_name, database_directory, data_type, file_upload_directory)  PK(config_id)

FD in User: username -> associated_unit

Can these two rows both exist?

```
User:
user_id | username | password | phone_number | associated_unit | role
--------+----------+----------+--------------+-----------------+-----
1       | 1        | 1        | 1            | 1               | 1
2       | 1        | 2        | 2            | 2               | 2
```

## 67552f0b13602ec03b41aa5a#5

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(Associated_Unit, Password, Phone_Number, Role, User_ID*, Username)  PK(User_ID)
  Financial_Document(Attachment_Path, Document_Category, Document_Content, Document_ID*, Document_Level, Document_Number, Document_Title, Issue_Date, Issuing_Unit, Remarks, Validity_Status)  PK(Document_ID)
  Notification(Issue_Date, Notification_Content, Notification_ID*, Notification_Status, Notification_Title, User_ID)  PK(Notification_ID)  User_ID->User(User_ID)
  System_Configuration(Admin_ID, Configuration_ID*, Data_Type, Database_Directory, File_Upload_Directory, System_Name)  PK(Configuration_ID)  Admin_ID->User(User_ID)
  Document_Management(Admin_ID*, Document_ID*, Operation_Time, Operation_Type)  PK(Admin_ID,Document_ID)  Admin_ID->User(User_ID); Document_ID->Financial_Document(Document_ID)

FD in Financial_Document: Document_Number -> Issuing_Unit

Can these two rows both exist?

```
Financial_Document:
Attachment_Path | Document_Category | Document_Content | Document_ID | Document_Level | Document_Number | Document_Title | Issue_Date | Issuing_Unit | Remarks | Validity_Status
----------------+-------------------+------------------+-------------+----------------+-----------------+----------------+------------+--------------+---------+----------------
1               | 1                 | 1                | 1           | 1              | 1               | 1              | 1          | 1            | 1       | 1
2               | 2                 | 2                | 2           | 2              | 1               | 2              | 2          | 2            | 2       | 2
```

## 67552f0a13602ec03b41a7be#6

The following is a description of an Internet Service Feedback Management System: The system is mainly used for managing user feedback. The system records users' basic information, including user ID, username, contact number, and email. Each feedback has a feedback ID, user ID, feedback content, feedback time, processing status, and processing result. The company has multiple customer service representatives, each with an employee ID, name, contact information, and work status. Each customer service representative can handle multiple feedback items. For each feedback processing, the system needs to record the processing time, processing result, and the processor.

Schema:
  User(user_id*, username, contact_number, email)  PK(user_id)
  Feedback(feedback_id*, user_id, feedback_content, feedback_time, processing_status, processing_result)  PK(feedback_id)  user_id->User(user_id)
  CustomerService(employee_id*, name, contact_information, work_status)  PK(employee_id)
  FeedbackProcessing(feedback_id*, employee_id*, processing_time, processing_result)  PK(feedback_id,employee_id)  feedback_id->Feedback(feedback_id); employee_id->CustomerService(employee_id)

FD in FeedbackProcessing: employee_id -> processing_time

Can these two rows both exist?

```
FeedbackProcessing:
feedback_id | employee_id | processing_time | processing_result
------------+-------------+-----------------+------------------
1           | 1           | 1               | 1
2           | 1           | 2               | 2
```

## 67552f0a13602ec03b41a90e#7

The system requirements analysis for managing customer evaluations and customer bank account information in an airline company is as follows:
Customer information management includes basic customer information such as user ID, name, and contact number.
Flight route management includes flight route ID, name, route, and time.
Customer evaluation management needs to record the customer ID, the evaluation content and score of the flight route. The flight route information is associated through AirlineID to ensure that each evaluation corresponds to a specific flight route. The customer information is associated through CustomerID to ensure that each evaluation corresponds to a specific customer.
Customer bank account management records the customer's bank account information, including account ID, account number, and balance. The customer information is associated through CustomerID to ensure that each bank account corresponds to a specific customer. At the same time, ensure the uniqueness of the account number to avoid duplication. 

Schema:
  Customer(user_id*, name, contact_number)  PK(user_id)
  FlightRoute(route_id*, name, route, time)  PK(route_id)
  Evaluation(customer_id*, route_id*, content, score)  PK(customer_id,route_id)  customer_id->Customer(user_id); route_id->FlightRoute(route_id)
  BankAccount(account_id*, account_number, balance, customer_id)  PK(account_id); UQ(account_number)  customer_id->Customer(user_id)

FD in BankAccount: account_number -> account_id

Can these two rows both exist?

```
BankAccount:
account_id | account_number | balance | customer_id
-----------+----------------+---------+------------
1          | 1              | 1       | 1
2          | 1              | 2       | 2
```

## 67552f0b13602ec03b41aab6#8

This is an online bookstore backend database system. For member management, the system records basic information for each member, including unique member ID, username, password, name, address, postal code, phone number, consumption amount and points. For book management, the system records basic information for each book, including unique book ID, category name, book title, author, publisher, publication date, ISBN and price. For order management, the system records basic information for each order, including unique order ID, member username, sales amount, order date and shipping date, where the order date cannot be later than the shipping date. Each order can contain multiple books, and the system needs to record the purchase quantity for each book.

Schema:
  Member(member_id*, username, password, name, address, postal_code, phone_number, consumption_amount, points)  PK(member_id)
  Book(book_id*, category_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id)
  Order(order_id*, member_username, sales_amount, order_date, shipping_date)  PK(order_id)
  OrderItem(order_id*, book_id*, purchase_quantity)  PK(order_id,book_id)  order_id->Order(order_id); book_id->Book(book_id)

FD in Member: username -> consumption_amount

Can these two rows both exist?

```
Member:
member_id | username | password | name | address | postal_code | phone_number | consumption_amount | points
----------+----------+----------+------+---------+-------------+--------------+--------------------+-------
1         | 1        | 1        | 1    | 1       | 1           | 1            | 1                  | 1
2         | 1        | 2        | 2    | 2       | 2           | 2            | 2                  | 2
```

## 67552f0a13602ec03b41aa04#9

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

FD in transactions: property_id, tenant_id -> status

Can these two rows both exist?

```
transactions:
property_id | tenant_id | lease_start_date | lease_end_date | total_rent | status | created_at | updated_at
------------+-----------+------------------+----------------+------------+--------+------------+-----------
1           | 1         | 1                | 1              | 1          | 1      | 1          | 1
1           | 1         | 2                | 2              | 2          | 2      | 2          | 2
```

## 67552f0a13602ec03b41a91b#10

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  users(user_id*, username, email, phone_number, registration_time, device_platform)  PK(user_id)
  products(product_id*, platform*, inventory_unit, price, currency)  PK(product_id,platform)
  purchases(order_number*, user_id, product_id, purchase_date, price, currency, platform, is_sandbox)  PK(order_number)  user_id->users(user_id); product_id,platform->products(product_id,platform)
  receipts(order_number*, receipt_voucher, receipt_data, hash_value)  PK(order_number)  order_number->purchases(order_number)
  subscriptions(user_id*, product_id*, order_number*, start_date, end_date, cycle_type, is_trial, is_promotional)  PK(user_id,product_id,order_number)  user_id->users(user_id); order_number->purchases(order_number)
  refunds(refund_id*, order_number, refund_date, amount, currency)  PK(refund_id)  order_number->purchases(order_number)

FD in users: username -> phone_number

Can these two rows both exist?

```
users:
user_id | username | email | phone_number | registration_time | device_platform
--------+----------+-------+--------------+-------------------+----------------
1       | 1        | 1     | 1            | 1                 | 1
2       | 1        | 2     | 2            | 2                 | 2
```

## 67552f0a13602ec03b41a91b#11

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  users(user_id*, username, email, phone_number, registration_time, device_platform)  PK(user_id)
  products(product_id*, platform*, inventory_unit, price, currency)  PK(product_id,platform)
  purchases(order_number*, user_id, product_id, purchase_date, price, currency, platform, is_sandbox)  PK(order_number)  user_id->users(user_id); product_id,platform->products(product_id,platform)
  receipts(order_number*, receipt_voucher, receipt_data, hash_value)  PK(order_number)  order_number->purchases(order_number)
  subscriptions(user_id*, product_id*, order_number*, start_date, end_date, cycle_type, is_trial, is_promotional)  PK(user_id,product_id,order_number)  user_id->users(user_id); order_number->purchases(order_number)
  refunds(refund_id*, order_number, refund_date, amount, currency)  PK(refund_id)  order_number->purchases(order_number)

FD in refunds: order_number -> refund_date

Can these two rows both exist?

```
refunds:
refund_id | order_number | refund_date | amount | currency
----------+--------------+-------------+--------+---------
1         | 1            | 1           | 1      | 1
2         | 1            | 2           | 2      | 2
```

## 67552f0a13602ec03b41a9b7#12

The key features of the system are as follows:
1.Class Management: Manage class information, including class name, department name, grade, etc.
2.Member Management: Manage the information of class members, including member ID, name, password, email, age, workplace, contact number, etc.
3.Announcement Management: Publish and manage class announcements, including announcement ID, announcement time, and announcement content.
4.Message Management: Manage class messages, allowing members to send messages. The system records sender ID, receiver ID, message content, send time, and read status.
5.Log Management: Record class logs, including log ID, log content, time, mood, etc. Each member can post their own logs.
6.Leave Management: Manage class messages, including message ID, message time, message content, and message count. Each member can leave messages.
7.Application Management: Handle applications submitted by class members, including application ID, application time, approval status, and application content.


Schema:
  Class(Class_ID*, Class_Name, Department_Name, Grade)  PK(Class_ID)
  Member(Age, Class_ID, Contact_Number, Email, Member_ID*, Name, Password, Workplace)  PK(Member_ID)  Class_ID->Class(Class_ID)
  Announcement(Announcement_Content, Announcement_ID*, Announcement_Time, Class_ID)  PK(Announcement_ID)  Class_ID->Class(Class_ID)
  Message(Message_Content, Read_Flag, Receiver_ID*, Send_Time*, Sender_ID*)  PK(Sender_ID,Receiver_ID,Send_Time)  Receiver_ID->Member(Member_ID); Sender_ID->Member(Member_ID)
  Log(Log_Content, Log_ID*, Member_ID, Mood, Time)  PK(Log_ID)  Member_ID->Member(Member_ID)
  Application(Application_Content, Application_ID*, Application_Time, Approval_Flag, Member_ID)  PK(Application_ID)  Member_ID->Member(Member_ID)

FD in Log: Member_ID, Time -> Mood

Can these two rows both exist?

```
Log:
Log_Content | Log_ID | Member_ID | Mood | Time
------------+--------+-----------+------+-----
1           | 1      | 1         | 1    | 1
2           | 2      | 1         | 2    | 1
```

## 67552f0b13602ec03b41aa19#13

Course Selection System primarily targets students and teachers, providing functions such as course selection, viewing course information, managing student and teacher information, etc. The specific requirements are as follows:
1.Student Information Management: Students need to register and log into the system, providing their student ID, name, gender, department, age, enrollment date, major, and login password. Students can view their personal information.
2.Teacher Information Management: Teachers need to register and log into the system, providing their employee ID, name, gender, password, title, department, and course ID. Teachers can view their personal information.
3.Course Information Management: The system should contain a course table, recording course ID, course name, prerequisite course ID, and credits. Both students and teachers can view course information.
4.Course Selection: After logging in, students can select courses, recording their student ID, course ID, and grades. Students can view their course selection status.
5.Teaching Information Management: Teachers can record the course ID they teach, the teaching location, and the class time. Students can view the teaching information of teachers.
6.Student Timetable Management: The system should record the student’s ID, selected course IDs, class times, and locations to generate a student timetable. Students can view their timetable.

Schema:
  Student(student_id*, name, gender, department, age, enrollment_date, major, password)  PK(student_id)
  Teacher(employee_id*, name, gender, password, title, department, course_id)  PK(employee_id)  course_id->Course(course_id)
  Course(course_id*, course_name, prerequisite_course_id, credits)  PK(course_id)  prerequisite_course_id->Course(course_id)
  CourseSelection(student_id*, course_id*, grade)  PK(student_id,course_id)  student_id->Student(student_id); course_id->Course(course_id)
  TeachingInfo(course_id*, teaching_location, class_time)  PK(course_id)  course_id->Course(course_id)
  Timetable(student_id*, course_id*, class_time, location)  PK(student_id,course_id)  student_id->Student(student_id); course_id->Course(course_id)

FD in Teacher: course_id -> name

Can these two rows both exist?

```
Teacher:
employee_id | name | gender | password | title | department | course_id
------------+------+--------+----------+-------+------------+----------
1           | 1    | 1      | 1        | 1     | 1          | 1
2           | 2    | 2      | 2        | 2     | 2          | 1
```

## 67552f0a13602ec03b41a886#14

The system is a metadata repository for task scheduling, specifically suited for the Quartz scheduling framework. Quartz is an open-source job scheduling framework widely used in Java applications, responsible for managing and scheduling timed tasks. The system supports task definition, trigger management, Cron scheduling, simple triggers, task instance management, and other functions. 

The core entities in the system include tasks, schedulers, triggers, and locks. The task entity mainly consists of task ID, task name, task description, class name, persistence flag, and concurrent execution flag. The task ID is the unique identifier, and all other properties depend on the task ID. The scheduler entity contains scheduler ID, scheduler name, scheduler status, scheduler configuration, and scheduler logs, with the scheduler ID being the unique identifier, and other Attributes describing the configuration and status of the scheduler. The trigger entity includes trigger ID and trigger name, recording basic information for all triggers in the system. Additionally, triggers are divided into sub-entities by type, such as simple triggers, Cron triggers, complex triggers, and Blob triggers, each type having different Attributes.

Simple triggers include trigger ID, trigger name, trigger type, repeat count, repeat interval, and triggered count; Cron triggers contain trigger ID, trigger name, trigger type, Cron expression, and timezone; complex triggers include trigger ID, trigger name, trigger type, and Attributes like string, integer, long integer, decimal, and boolean; Blob triggers possess trigger ID, trigger name, trigger type, and binary Attributes. The lock entity is used to control concurrency in the task scheduling process, with Attributes including lock ID, lock name, lock status, and lock description.

The relationships within the system are also crucial. The task-to-trigger relationship table records the association between each task and its triggers, containing task ID, trigger ID, next execution time, last execution time, priority, trigger status, start time, end time, calendar name, and fault instruction. Each task can use multiple triggers, and each trigger may also be associated with multiple tasks. The scheduler-to-task relationship table describes which schedulers schedule which tasks, linking scheduler ID, task ID, and trigger ID. The scheduler-to-lock relationship table records the relationship between schedulers and locks, ensuring lock management in a multi-instance environment, Attributes include scheduler ID, lock ID, acquisition time, and release time. 

These entities and relationships constitute the basic framework of the task scheduling system, ensuring task scheduling, execution, and concurrency control, adapting to complex scheduling requirements and multi-instance environments.


Schema:
  Task(Class_Name, Concurrent_Execution_Flag, Persistence_Flag, Task_Description, Task_ID*, Task_Name)  PK(Task_ID)
  Trigger_Summary(Trigger_ID*, Trigger_Name)  PK(Trigger_ID)
  Scheduler(Scheduler_Configuration, Scheduler_ID*, Scheduler_Log, Scheduler_Name, Scheduler_Status)  PK(Scheduler_ID)
  Simple_Trigger(Count_Of_Triggers, Repeat_Count, Repeat_Interval, Trigger_ID*, Trigger_Name, Trigger_Type)  PK(Trigger_ID)
  Cron_Trigger(Cron_Expression, Timezone, Trigger_ID*, Trigger_Name, Trigger_Type)  PK(Trigger_ID)
  Complex_Trigger(Boolean_Attributes, Decimal_Attributes, Integer_Attributes, Long_Integer_Attributes, String_Attributes, Trigger_ID*, Trigger_Name, Trigger_Type)  PK(Trigger_ID)
  Blob_Trigger(Binary_Attributes, Trigger_ID*, Trigger_Name, Trigger_Type)  PK(Trigger_ID)
  Lock(Lock_Description, Lock_ID*, Lock_Name, Lock_Status)  PK(Lock_ID)
  Task_Uses_Trigger(Calendar_Name, End_Time, Fault_Instruction, Last_Execution_Time, Next_Execution_Time, Priority, Start_Time, Task_ID*, Trigger_ID*, Trigger_Status)  PK(Task_ID,Trigger_ID)  Task_ID->Task(Task_ID); Trigger_ID->Trigger_Summary(Trigger_ID)
  Scheduler_Schedules_Task(Scheduler_ID*, Task_ID*, Trigger_ID*)  PK(Scheduler_ID,Task_ID,Trigger_ID)  Scheduler_ID->Scheduler(Scheduler_ID); Task_ID->Task(Task_ID); Trigger_ID->Trigger_Summary(Trigger_ID)
  Scheduler_Acquires_Lock(Acquisition_Time, Lock_ID*, Release_Time, Scheduler_ID*)  PK(Scheduler_ID,Lock_ID)  Lock_ID->Lock(Lock_ID); Scheduler_ID->Scheduler(Scheduler_ID)

FD in Task_Uses_Trigger: Trigger_ID -> Next_Execution_Time

Can these two rows both exist?

```
Task_Uses_Trigger:
Calendar_Name | End_Time | Fault_Instruction | Last_Execution_Time | Next_Execution_Time | Priority | Start_Time | Task_ID | Trigger_ID | Trigger_Status
--------------+----------+-------------------+---------------------+---------------------+----------+------------+---------+------------+---------------
1             | 1        | 1                 | 1                   | 1                   | 1        | 1          | 1       | 1          | 1
2             | 2        | 2                 | 2                   | 2                   | 2        | 2          | 2       | 1          | 2
```

## 67552f0a13602ec03b41a951#15

The business management system is described as follows:
The system manages multiple enterprises, with enterprise information including name and creation time.
Each enterprise has multiple employees, with employee information including name, email, password, identification number, role, creation time, and update time.
Each role has different hourly wages, daily working hours, and lunchtime.
Each employee has multiple attendance records, with attendance record information including check-in time, remarks, and check-in location.
Additionally, employees can create to-do items, with to-do item information including task description, completion status, creation time, and update time.

Schema:
  enterprise(Creation_Time, Enterprise_ID*, Enterprise_Name)  PK(Enterprise_ID)
  role(Daily_Working_Hours, Hourly_Wage, Lunch_Time, Role_ID*)  PK(Role_ID)
  employee(Creation_Time, Email, Employee_ID*, Enterprise_ID, Identification_Number, Name, Password, Role_ID, Update_Time)  PK(Employee_ID)  Enterprise_ID->enterprise(Enterprise_ID); Role_ID->role(Role_ID)
  attendance_record(Check_in_Location, Check_in_Time*, Employee_ID*, Remarks)  PK(Employee_ID,Check_in_Time)  Employee_ID->employee(Employee_ID)
  to_do_item(Completion_Status, Creation_Time*, Employee_ID*, Task_Description, Update_Time)  PK(Employee_ID,Creation_Time)  Employee_ID->employee(Employee_ID)

FD in employee: Email -> Enterprise_ID

Can these two rows both exist?

```
employee:
Creation_Time | Email | Employee_ID | Enterprise_ID | Identification_Number | Name | Password | Role_ID | Update_Time
--------------+-------+-------------+---------------+-----------------------+------+----------+---------+------------
1             | 1     | 1           | 1             | 1                     | 1    | 1        | 1       | 1
2             | 1     | 2           | 2             | 2                     | 2    | 2        | 2       | 2
```

## 67552f0a13602ec03b41a91b#16

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  User(Email, Phone_Number, Platform, Registration_Time, Update_Time, User_ID*, Username)  PK(User_ID)
  Product(Creation_Time, Currency, Description, Inventory_Unit, Platform, Price, Product_ID*, Product_Name, Update_Time)  PK(Product_ID)
  Receipt(Creation_Time, Hash_Value, Receipt_Data, Receipt_ID*)  PK(Receipt_ID)
  User_Subscribed_Products(End_Date, Product_ID*, Promotional_Period, Renewal_Status, Start_Date, Subscription_Status, Subscription_Time*, Trial_Period, User_ID*, Validity_Type)  PK(User_ID,Product_ID,Subscription_Time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_Refunded_Products(Product_ID*, Refund_Amount, Refund_Date, Refund_Status, Refund_Time*, User_ID*)  PK(User_ID,Product_ID,Refund_Time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_Purchased_Products(Currency, Hash_Value, Order_Number*, Product_ID*, Purchase_Platform, Purchase_Price, Purchase_Time, Receipt_ID, Refund_Status, Subscription_Status, User_ID*)  PK(User_ID,Product_ID,Order_Number)  Product_ID->Product(Product_ID); Receipt_ID->Receipt(Receipt_ID); User_ID->User(User_ID)

FD in User_Subscribed_Products: User_ID, Product_ID -> Renewal_Status

Can these two rows both exist?

```
User_Subscribed_Products:
End_Date | Product_ID | Promotional_Period | Renewal_Status | Start_Date | Subscription_Status | Subscription_Time | Trial_Period | User_ID | Validity_Type
---------+------------+--------------------+----------------+------------+---------------------+-------------------+--------------+---------+--------------
1        | 1          | 1                  | 1              | 1          | 1                   | 1                 | 1            | 1       | 1
2        | 1          | 2                  | 2              | 2          | 2                   | 2                 | 2            | 1       | 2
```

## 67552f0a13602ec03b41a877#17

Business Requirements Description:
This database can be used for an online seat reservation system, such as for cinemas, theaters, or conference halls. The system can record and manage seat information for different areas, including seat locations (X-coordinate, Y-coordinate, row, column), type, price, creation time, update time, etc. The system can mark the validity of seats using a flag field, such as whether a seat has been reserved or purchased. The system supports multiple seat layout templates, including template name and description, which are suitable for different occasions or time periods. Users have a unique ID, name, contact number, and email address. Users can query available seats based on seat location, type, price, etc. Users can select seats online for reservation or purchase, and the system will update the seat status accordingly.

Schema:
  seat_layout_template(template_id*, template_name, description)  PK(template_id)
  seat(seat_id*, template_id, x_coordinate, y_coordinate, row, column, seat_type, price, creation_time, update_time, is_valid)  PK(seat_id)  template_id->seat_layout_template(template_id)
  user(user_id*, name, contact_number, email)  PK(user_id)
  reservation(user_id*, seat_id*, reservation_time*, status)  PK(user_id,seat_id,reservation_time)  user_id->user(user_id); seat_id->seat(seat_id)

FD in seat: template_id -> seat_type

Can these two rows both exist?

```
seat:
seat_id | template_id | x_coordinate | y_coordinate | row | column | seat_type | price | creation_time | update_time | is_valid
--------+-------------+--------------+--------------+-----+--------+-----------+-------+---------------+-------------+---------
1       | 1           | 1            | 1            | 1   | 1      | 1         | 1     | 1             | 1           | 1
2       | 1           | 2            | 2            | 2   | 2      | 2         | 2     | 2             | 2           | 2
```

## 67552f0a13602ec03b41a877#18

Business Requirements Description:
This database can be used for an online seat reservation system, such as for cinemas, theaters, or conference halls. The system can record and manage seat information for different areas, including seat locations (X-coordinate, Y-coordinate, row, column), type, price, creation time, update time, etc. The system can mark the validity of seats using a flag field, such as whether a seat has been reserved or purchased. The system supports multiple seat layout templates, including template name and description, which are suitable for different occasions or time periods. Users have a unique ID, name, contact number, and email address. Users can query available seats based on seat location, type, price, etc. Users can select seats online for reservation or purchase, and the system will update the seat status accordingly.

Schema:
  seat_layout_template(template_id*, template_name, description)  PK(template_id)
  seat(seat_id*, template_id, x_coordinate, y_coordinate, row, column, seat_type, price, creation_time, update_time, is_valid)  PK(seat_id)  template_id->seat_layout_template(template_id)
  user(user_id*, name, contact_number, email)  PK(user_id)
  reservation(user_id*, seat_id*, reservation_time*, status)  PK(user_id,seat_id,reservation_time)  user_id->user(user_id); seat_id->seat(seat_id)

FD in seat: template_id -> y_coordinate

Can these two rows both exist?

```
seat:
seat_id | template_id | x_coordinate | y_coordinate | row | column | seat_type | price | creation_time | update_time | is_valid
--------+-------------+--------------+--------------+-----+--------+-----------+-------+---------------+-------------+---------
1       | 1           | 1            | 1            | 1   | 1      | 1         | 1     | 1             | 1           | 1
2       | 1           | 2            | 2            | 2   | 2      | 2         | 2     | 2             | 2           | 2
```

## 67552f0a13602ec03b41a91b#19

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  users(user_id*, username, email, phone_number, registration_time, device_platform)  PK(user_id)
  products(product_id*, platform*, inventory_unit, price, currency)  PK(product_id,platform)
  purchases(order_number*, user_id, product_id, purchase_date, price, currency, platform, is_sandbox)  PK(order_number)  user_id->users(user_id); product_id,platform->products(product_id,platform)
  receipts(order_number*, receipt_voucher, receipt_data, hash_value)  PK(order_number)  order_number->purchases(order_number)
  subscriptions(user_id*, product_id*, order_number*, start_date, end_date, cycle_type, is_trial, is_promotional)  PK(user_id,product_id,order_number)  user_id->users(user_id); order_number->purchases(order_number)
  refunds(refund_id*, order_number, refund_date, amount, currency)  PK(refund_id)  order_number->purchases(order_number)

FD in users: phone_number -> username

Can these two rows both exist?

```
users:
user_id | username | email | phone_number | registration_time | device_platform
--------+----------+-------+--------------+-------------------+----------------
1       | 1        | 1     | 1            | 1                 | 1
2       | 2        | 2     | 1            | 2                 | 2
```

## 67552f0a13602ec03b41a91b#20

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  users(user_id*, username, email, phone_number, registration_time, device_platform)  PK(user_id)
  products(product_id*, platform*, inventory_unit, price, currency)  PK(product_id,platform)
  purchases(order_number*, user_id, product_id, purchase_date, price, currency, platform, is_sandbox)  PK(order_number)  user_id->users(user_id); product_id,platform->products(product_id,platform)
  receipts(order_number*, receipt_voucher, receipt_data, hash_value)  PK(order_number)  order_number->purchases(order_number)
  subscriptions(user_id*, product_id*, order_number*, start_date, end_date, cycle_type, is_trial, is_promotional)  PK(user_id,product_id,order_number)  user_id->users(user_id); order_number->purchases(order_number)
  refunds(refund_id*, order_number, refund_date, amount, currency)  PK(refund_id)  order_number->purchases(order_number)

FD in purchases: user_id, product_id, purchase_date -> order_number

Can these two rows both exist?

```
purchases:
order_number | user_id | product_id | purchase_date | price | currency | platform | is_sandbox
-------------+---------+------------+---------------+-------+----------+----------+-----------
1            | 1       | 1          | 1             | 1     | 1        | 1        | 1
2            | 1       | 1          | 1             | 2     | 2        | 2        | 2
```

## 67552f0b13602ec03b41aa5a#21

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(user_id*, username, password, phone_number, associated_unit, role)  PK(user_id)
  FinancialDocument(document_id*, document_title, document_number, issuing_unit, issue_date, document_category, document_level, validity_status, remarks, document_content, attachment_path)  PK(document_id)
  DocumentOperation(document_id*, operator_id*, operation_time*, operation_type)  PK(document_id,operator_id,operation_time)  document_id->FinancialDocument(document_id); operator_id->User(user_id)
  Notification(notification_id*, publisher_id, notification_content, issue_date, notification_status)  PK(notification_id)  publisher_id->User(user_id)
  SystemConfiguration(config_id*, system_name, database_directory, data_type, file_upload_directory)  PK(config_id)

FD in User: username -> password

Can these two rows both exist?

```
User:
user_id | username | password | phone_number | associated_unit | role
--------+----------+----------+--------------+-----------------+-----
1       | 1        | 1        | 1            | 1               | 1
2       | 1        | 2        | 2            | 2               | 2
```

## 67552f0a13602ec03b41aa04#22

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

FD in transactions: property_id, tenant_id -> total_rent

Can these two rows both exist?

```
transactions:
property_id | tenant_id | lease_start_date | lease_end_date | total_rent | status | created_at | updated_at
------------+-----------+------------------+----------------+------------+--------+------------+-----------
1           | 1         | 1                | 1              | 1          | 1      | 1          | 1
1           | 1         | 2                | 2              | 2          | 2      | 2          | 2
```

## 67552f0a13602ec03b41a8f5#23

Academic administration system business requirement description: The school has multiple colleges, each with a college name, college location, total number of staff, and total number of students. Each college consists of multiple students and teachers. Each student has a Student ID, name, gender, date of birth, age, telephone, registration time, and associated college ID. Each teacher has a Teacher ID, gender, name, age, contact information, title, and associated college ID. The school offers multiple courses, each with a Course ID, name, credit number, teaching Teacher ID, course summary, class hours, and classroom. Students can enroll in multiple courses, and each enrollment requires recording the Student ID, Course ID, enrollment time, and course grade.

Schema:
  College(College_ID*, College_Location, College_Name, Total_Number_of_Staff, Total_Number_of_Students)  PK(College_ID)
  Student(Age, Associated_College_ID, Date_of_Birth, Gender, Name, Registration_Time, Student_ID*, Telephone)  PK(Student_ID)  Associated_College_ID->College(College_ID)
  Teacher(Age, Associated_College_ID, Contact_Information, Gender, Name, Teacher_ID*, Title)  PK(Teacher_ID)  Associated_College_ID->College(College_ID)
  Course(Class_Hours, Classroom, Course_ID*, Course_Summary, Credit_Number, Name, Teaching_Teacher_ID)  PK(Course_ID)  Teaching_Teacher_ID->Teacher(Teacher_ID)
  Course_Enrollment_and_Grade(Course_Grade, Course_ID*, Enrollment_Time*, Student_ID*)  PK(Student_ID,Course_ID,Enrollment_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)

FD in Course: Teaching_Teacher_ID -> Name

Can these two rows both exist?

```
Course:
Class_Hours | Classroom | Course_ID | Course_Summary | Credit_Number | Name | Teaching_Teacher_ID
------------+-----------+-----------+----------------+---------------+------+--------------------
1           | 1         | 1         | 1              | 1             | 1    | 1
2           | 2         | 2         | 2              | 2             | 2    | 1
```

## 67552f0a13602ec03b41a8f5#24

Academic administration system business requirement description: The school has multiple colleges, each with a college name, college location, total number of staff, and total number of students. Each college consists of multiple students and teachers. Each student has a Student ID, name, gender, date of birth, age, telephone, registration time, and associated college ID. Each teacher has a Teacher ID, gender, name, age, contact information, title, and associated college ID. The school offers multiple courses, each with a Course ID, name, credit number, teaching Teacher ID, course summary, class hours, and classroom. Students can enroll in multiple courses, and each enrollment requires recording the Student ID, Course ID, enrollment time, and course grade.

Schema:
  College(College_ID*, College_Location, College_Name, Total_Number_of_Staff, Total_Number_of_Students)  PK(College_ID)
  Student(Age, Associated_College_ID, Date_of_Birth, Gender, Name, Registration_Time, Student_ID*, Telephone)  PK(Student_ID)  Associated_College_ID->College(College_ID)
  Teacher(Age, Associated_College_ID, Contact_Information, Gender, Name, Teacher_ID*, Title)  PK(Teacher_ID)  Associated_College_ID->College(College_ID)
  Course(Class_Hours, Classroom, Course_ID*, Course_Summary, Credit_Number, Name, Teaching_Teacher_ID)  PK(Course_ID)  Teaching_Teacher_ID->Teacher(Teacher_ID)
  Course_Enrollment_and_Grade(Course_Grade, Course_ID*, Enrollment_Time*, Student_ID*)  PK(Student_ID,Course_ID,Enrollment_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)

FD in Course: Teaching_Teacher_ID -> Classroom

Can these two rows both exist?

```
Course:
Class_Hours | Classroom | Course_ID | Course_Summary | Credit_Number | Name | Teaching_Teacher_ID
------------+-----------+-----------+----------------+---------------+------+--------------------
1           | 1         | 1         | 1              | 1             | 1    | 1
2           | 2         | 2         | 2              | 2             | 2    | 1
```

## 67552f0a13602ec03b41a8c0#25

This is an email marketing system for managing user accounts, email campaigns, mailing lists, subscriber relationships, and campaign message status. For user management, the system manages user account information, including name, email address, and account status, supporting account creation, deletion, and status updates. For email campaign management, the system supports creating and managing email campaigns, including campaign subject, content, status, and scheduled sending time. Campaigns can be associated with multiple mailing lists, and the system supports campaign planning, sending, cancellation, and failure status management. For mailing list management, the system supports creating and managing mailing lists, including list name and status, with each list being associated with a user account, supporting list creation, deletion, and status updates. For subscriber management, the system manages subscriber information, including name, email address, and subscription status, with each subscriber being associated with a user account, supporting subscriber creation, deletion, unsubscription, and status updates. For subscription relationship management, the system manages relationships between subscribers and mailing lists, supporting subscription relationship creation and deletion. For message status management, the system records creation time and message status for each subscriber in each email campaign, supporting message pending, sent, cancelled, and failed status management.

Schema:
  users(user_id*, name, email_address, account_status)  PK(user_id)
  mailing_lists(list_id*, list_name, list_status, owner_user_id)  PK(list_id)  owner_user_id->users(user_id)
  campaigns(campaign_id*, subject, content, campaign_status, scheduled_time)  PK(campaign_id)
  subscribers(subscriber_id*, name, email_address, subscription_status, owner_user_id)  PK(subscriber_id)  owner_user_id->users(user_id)
  list_subscriptions(subscriber_id*, list_id*)  PK(subscriber_id,list_id)  subscriber_id->subscribers(subscriber_id); list_id->mailing_lists(list_id)
  campaign_messages(campaign_id*, subscriber_id*, creation_time, message_status)  PK(campaign_id,subscriber_id)  campaign_id->campaigns(campaign_id); subscriber_id->subscribers(subscriber_id)
  campaign_list_associations(campaign_id*, list_id*)  PK(campaign_id,list_id)  campaign_id->campaigns(campaign_id); list_id->mailing_lists(list_id)

FD in campaign_messages: campaign_id -> creation_time

Can these two rows both exist?

```
campaign_messages:
campaign_id | subscriber_id | creation_time | message_status
------------+---------------+---------------+---------------
1           | 1             | 1             | 1
1           | 2             | 2             | 2
```

## 67552f0a13602ec03b41a7f9#26

A retail merchant requires a system to manage member information, including Member ID, Name, Phone Number, and Points. The merchant operates multiple products and needs to record Product ID and Product Name. Each time a member shops, the system must record the Shopping Time, Store ID, Product ID, Quantity, and Total Price. The system also needs to classify members into levels, with level indicators including cumulative points range and shopping frequency range.

Schema:
  Member(member_id*, name, phone_number, points, level)  PK(member_id)
  Product(product_id*, product_name)  PK(product_id)
  ShoppingRecord(member_id*, shopping_time*, store_id*, product_id*, quantity, total_price)  PK(member_id,shopping_time,store_id,product_id)  member_id->Member(member_id); product_id->Product(product_id)

FD in Member: points -> level

Can these two rows both exist?

```
Member:
member_id | name | phone_number | points | level
----------+------+--------------+--------+------
1         | 1    | 1            | 1      | 1
2         | 2    | 2            | 1      | 2
```

## 67552f0b13602ec03b41aa5a#27

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(Associated_Unit, Password, Phone_Number, Role, User_ID*, Username)  PK(User_ID)
  Financial_Document(Attachment_Path, Document_Category, Document_Content, Document_ID*, Document_Level, Document_Number, Document_Title, Issue_Date, Issuing_Unit, Remarks, Validity_Status)  PK(Document_ID)
  Notification(Issue_Date, Notification_Content, Notification_ID*, Notification_Status, Notification_Title, User_ID)  PK(Notification_ID)  User_ID->User(User_ID)
  System_Configuration(Admin_ID, Configuration_ID*, Data_Type, Database_Directory, File_Upload_Directory, System_Name)  PK(Configuration_ID)  Admin_ID->User(User_ID)
  Document_Management(Admin_ID*, Document_ID*, Operation_Time, Operation_Type)  PK(Admin_ID,Document_ID)  Admin_ID->User(User_ID); Document_ID->Financial_Document(Document_ID)

FD in System_Configuration: Admin_ID -> File_Upload_Directory

Can these two rows both exist?

```
System_Configuration:
Admin_ID | Configuration_ID | Data_Type | Database_Directory | File_Upload_Directory | System_Name
---------+------------------+-----------+--------------------+-----------------------+------------
1        | 1                | 1         | 1                  | 1                     | 1
1        | 2                | 2         | 2                  | 2                     | 2
```

## 67552f0a13602ec03b41a91b#28

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  users(user_id*, username, email, phone_number, registration_time, device_platform)  PK(user_id)
  products(product_id*, platform*, inventory_unit, price, currency)  PK(product_id,platform)
  purchases(order_number*, user_id, product_id, purchase_date, price, currency, platform, is_sandbox)  PK(order_number)  user_id->users(user_id); product_id,platform->products(product_id,platform)
  receipts(order_number*, receipt_voucher, receipt_data, hash_value)  PK(order_number)  order_number->purchases(order_number)
  subscriptions(user_id*, product_id*, order_number*, start_date, end_date, cycle_type, is_trial, is_promotional)  PK(user_id,product_id,order_number)  user_id->users(user_id); order_number->purchases(order_number)
  refunds(refund_id*, order_number, refund_date, amount, currency)  PK(refund_id)  order_number->purchases(order_number)

FD in purchases: user_id, product_id -> currency

Can these two rows both exist?

```
purchases:
order_number | user_id | product_id | purchase_date | price | currency | platform | is_sandbox
-------------+---------+------------+---------------+-------+----------+----------+-----------
1            | 1       | 1          | 1             | 1     | 1        | 1        | 1
2            | 1       | 1          | 2             | 2     | 2        | 2        | 2
```

## 67552f0a13602ec03b41a8c0#29

This is an email marketing system for managing user accounts, email campaigns, mailing lists, subscriber relationships, and campaign message status. For user management, the system manages user account information, including name, email address, and account status, supporting account creation, deletion, and status updates. For email campaign management, the system supports creating and managing email campaigns, including campaign subject, content, status, and scheduled sending time. Campaigns can be associated with multiple mailing lists, and the system supports campaign planning, sending, cancellation, and failure status management. For mailing list management, the system supports creating and managing mailing lists, including list name and status, with each list being associated with a user account, supporting list creation, deletion, and status updates. For subscriber management, the system manages subscriber information, including name, email address, and subscription status, with each subscriber being associated with a user account, supporting subscriber creation, deletion, unsubscription, and status updates. For subscription relationship management, the system manages relationships between subscribers and mailing lists, supporting subscription relationship creation and deletion. For message status management, the system records creation time and message status for each subscriber in each email campaign, supporting message pending, sent, cancelled, and failed status management.

Schema:
  users(user_id*, name, email_address, account_status)  PK(user_id)
  mailing_lists(list_id*, list_name, list_status, owner_user_id)  PK(list_id)  owner_user_id->users(user_id)
  campaigns(campaign_id*, subject, content, campaign_status, scheduled_time)  PK(campaign_id)
  subscribers(subscriber_id*, name, email_address, subscription_status, owner_user_id)  PK(subscriber_id)  owner_user_id->users(user_id)
  list_subscriptions(subscriber_id*, list_id*)  PK(subscriber_id,list_id)  subscriber_id->subscribers(subscriber_id); list_id->mailing_lists(list_id)
  campaign_messages(campaign_id*, subscriber_id*, creation_time, message_status)  PK(campaign_id,subscriber_id)  campaign_id->campaigns(campaign_id); subscriber_id->subscribers(subscriber_id)
  campaign_list_associations(campaign_id*, list_id*)  PK(campaign_id,list_id)  campaign_id->campaigns(campaign_id); list_id->mailing_lists(list_id)

FD in mailing_lists: owner_user_id -> list_name

Can these two rows both exist?

```
mailing_lists:
list_id | list_name | list_status | owner_user_id
--------+-----------+-------------+--------------
1       | 1         | 1           | 1
2       | 2         | 2           | 1
```

## 67552f0a13602ec03b41a91b#30

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  User(Email, Phone_Number, Platform, Registration_Time, Update_Time, User_ID*, Username)  PK(User_ID)
  Product(Creation_Time, Currency, Description, Inventory_Unit, Platform, Price, Product_ID*, Product_Name, Update_Time)  PK(Product_ID)
  Receipt(Creation_Time, Hash_Value, Receipt_Data, Receipt_ID*)  PK(Receipt_ID)
  User_Subscribed_Products(End_Date, Product_ID*, Promotional_Period, Renewal_Status, Start_Date, Subscription_Status, Subscription_Time*, Trial_Period, User_ID*, Validity_Type)  PK(User_ID,Product_ID,Subscription_Time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_Refunded_Products(Product_ID*, Refund_Amount, Refund_Date, Refund_Status, Refund_Time*, User_ID*)  PK(User_ID,Product_ID,Refund_Time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_Purchased_Products(Currency, Hash_Value, Order_Number*, Product_ID*, Purchase_Platform, Purchase_Price, Purchase_Time, Receipt_ID, Refund_Status, Subscription_Status, User_ID*)  PK(User_ID,Product_ID,Order_Number)  Product_ID->Product(Product_ID); Receipt_ID->Receipt(Receipt_ID); User_ID->User(User_ID)

FD in User: Phone_Number -> Email

Can these two rows both exist?

```
User:
Email | Phone_Number | Platform | Registration_Time | Update_Time | User_ID | Username
------+--------------+----------+-------------------+-------------+---------+---------
1     | 1            | 1        | 1                 | 1           | 1       | 1
2     | 1            | 2        | 2                 | 2           | 2       | 2
```

## 67552f0a13602ec03b41a99d#31

Student Management System Requirements Description:
This is a student management system. The main features of the system include:
1. Student Information Management: Includes information such as name, gender, school, department, and major.
2. Identification Information Management: Includes information such as identification number, name, gender, age, and address. Each student has unique identification information.

Schema:
  Identification(Address, Age, Gender, Identification_Number*, Name)  PK(Identification_Number)
  Student(Department, Gender, Identification_Number, Major, Name, School, Student_ID*)  PK(Student_ID)  Identification_Number->Identification(Identification_Number)

FD in Student: Identification_Number -> Gender

Can these two rows both exist?

```
Student:
Department | Gender | Identification_Number | Major | Name | School | Student_ID
-----------+--------+-----------------------+-------+------+--------+-----------
1          | 1      | 1                     | 1     | 1    | 1      | 1
2          | 2      | 1                     | 2     | 2    | 2      | 2
```

## 67552f0b13602ec03b41aab6#32

This is an online bookstore backend database system. For member management, the system records basic information for each member, including unique member ID, username, password, name, address, postal code, phone number, consumption amount and points. For book management, the system records basic information for each book, including unique book ID, category name, book title, author, publisher, publication date, ISBN and price. For order management, the system records basic information for each order, including unique order ID, member username, sales amount, order date and shipping date, where the order date cannot be later than the shipping date. Each order can contain multiple books, and the system needs to record the purchase quantity for each book.

Schema:
  Member(Address, Consumption_amount, Member_ID*, Name, Password, Phone, Points, Postal_code, Username)  PK(Member_ID)
  Book(Author, Book_title, Category_name, ISBN*, Price, Publication_date, Publisher)  PK(ISBN)
  Order(Member_ID, Order_ID*, Order_date, Sales_amount, Shipping_date)  PK(Order_ID)  Member_ID->Member(Member_ID)
  Purchase(ISBN*, Order_ID*, Quantity)  PK(Order_ID,ISBN)  ISBN->Book(ISBN); Order_ID->Order(Order_ID)

FD in Order: Member_ID -> Shipping_date

Can these two rows both exist?

```
Order:
Member_ID | Order_ID | Order_date | Sales_amount | Shipping_date
----------+----------+------------+--------------+--------------
1         | 1        | 1          | 1            | 1
1         | 2        | 2          | 2            | 2
```

## 67552f0a13602ec03b41a90d#33

This database is designed for an e-commerce system, which manages customer information, address details, product information, and order processing. The main functions include:
1.Customer Management: Stores and manages the basic information of customers, such as customer ID, first name, last name, email, birthday, etc. It also tracks the creation, update, and deletion (soft delete) timestamps.
2.Address Management: Stores address details for customers, including address line, postal code, city, state, and country. It distinguishes between billing and shipping addresses and tracks the creation, update, and deletion (soft delete) timestamps.
3.Product Management: Manages product details, such as product ID, name, code, price, and description. It also records the creation, update, and deletion (soft delete) timestamps.
4.Order Management: Stores order information, including order ID and customer ID. It also tracks the creation, update, and deletion (soft delete) timestamps. Orders can have a many-to-many relationship with products, meaning an order can contain multiple products, and a product can appear in multiple orders.

Schema:
  Customer(Birthday, Creation_Time, Customer_ID*, Deletion_Time, Email, First_Name, Last_Name, Update_Time)  PK(Customer_ID)
  Product(Code, Creation_Time, Deletion_Time, Description, Name, Price, Product_ID*, Update_Time)  PK(Product_ID)
  Address(Address_ID*, Address_Line, City, Country, Creation_Time, Customer_ID, Deletion_Time, Postal_Code, State, Type, Update_Time)  PK(Address_ID)  Customer_ID->Customer(Customer_ID)
  Order(Creation_Time, Customer_ID, Deletion_Time, Order_ID*, Update_Time)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Order_and_Product(Order_ID*, Product_ID*, Quantity)  PK(Order_ID,Product_ID)  Order_ID->Order(Order_ID); Product_ID->Product(Product_ID)

FD in Address: Customer_ID, Type -> Address_ID

Can these two rows both exist?

```
Address:
Address_ID | Address_Line | City | Country | Creation_Time | Customer_ID | Deletion_Time | Postal_Code | State | Type | Update_Time
-----------+--------------+------+---------+---------------+-------------+---------------+-------------+-------+------+------------
1          | 1            | 1    | 1       | 1             | 1           | 1             | 1           | 1     | 1    | 1
2          | 2            | 2    | 2       | 2             | 1           | 2             | 2           | 2     | 1    | 2
```

## 67552f0b13602ec03b41aa5a#34

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(user_id*, username, password, phone_number, associated_unit, role)  PK(user_id)
  FinancialDocument(document_id*, document_title, document_number, issuing_unit, issue_date, document_category, document_level, validity_status, remarks, document_content, attachment_path)  PK(document_id)
  DocumentOperation(document_id*, operator_id*, operation_time*, operation_type)  PK(document_id,operator_id,operation_time)  document_id->FinancialDocument(document_id); operator_id->User(user_id)
  Notification(notification_id*, publisher_id, notification_content, issue_date, notification_status)  PK(notification_id)  publisher_id->User(user_id)
  SystemConfiguration(config_id*, system_name, database_directory, data_type, file_upload_directory)  PK(config_id)

FD in User: phone_number -> username

Can these two rows both exist?

```
User:
user_id | username | password | phone_number | associated_unit | role
--------+----------+----------+--------------+-----------------+-----
1       | 1        | 1        | 1            | 1               | 1
2       | 2        | 2        | 1            | 2               | 2
```

## 67552f0a13602ec03b41a7be#35

The following is a description of an Internet Service Feedback Management System: The system is mainly used for managing user feedback. The system records users' basic information, including user ID, username, contact number, and email. Each feedback has a feedback ID, user ID, feedback content, feedback time, processing status, and processing result. The company has multiple customer service representatives, each with an employee ID, name, contact information, and work status. Each customer service representative can handle multiple feedback items. For each feedback processing, the system needs to record the processing time, processing result, and the processor.

Schema:
  User(Contact_number, Email, User_ID*, Username)  PK(User_ID)
  Customer_service_representative(Contact_information, Employee_ID*, Name, Work_status)  PK(Employee_ID)
  Feedback(Feedback_ID*, Feedback_content, Feedback_time, Processing_status, User_ID)  PK(Feedback_ID)  User_ID->User(User_ID)
  Feedback_result(Feedback_ID*, Processing_result, Processing_time, Processor_employee_ID)  PK(Feedback_ID)  Feedback_ID->Feedback(Feedback_ID); Processor_employee_ID->Customer_service_representative(Employee_ID)

FD in User: Email -> Contact_number

Can these two rows both exist?

```
User:
Contact_number | Email | User_ID | Username
---------------+-------+---------+---------
1              | 1     | 1       | 1
2              | 1     | 2       | 2
```

## 67552f0b13602ec03b41ab37#36

This is a real estate information management system. For property management, the system records basic information for each property, including unique property ID, property certificate, address, construction year, built area, sale price, property photos and sales status (for sale, sold, off market), with additional apartment-specific information required for apartment-type properties. For real estate agent management, the system records basic information for each agent, including unique agent ID, name, home address and contact number. Each property can only be managed by one agent at a time, and the system needs to record the responsibility period (start time, end time). For user management, the system records basic information for each user, including unique user ID, username, password and role (real estate agent or system administrator). Users need to pass authentication before logging into the system. After logging in, real estate agents can enter information for properties they are responsible for selling, but this requires system administrator approval and authorization. All users can query property information, while system administrators can also export property information lists and periodically organize sales status, removing properties that are no longer for sale from the system.

Schema:
  Property(Address, Built_area, Construction_year, Is_apartment, Property_ID*, Property_certificate, Property_photos, Sale_price, Sales_status)  PK(Property_ID)
  Agent(Agent_ID*, Contact_number, Home_address, Name)  PK(Agent_ID)
  User(Password, Role, User_ID*, Username)  PK(User_ID)
  Responsibility(Agent_ID*, Property_ID*, Responsibility_end_time, Responsibility_start_time)  PK(Agent_ID,Property_ID)  Agent_ID->Agent(Agent_ID); Property_ID->Property(Property_ID)

FD in Property: Property_certificate -> Address

Can these two rows both exist?

```
Property:
Address | Built_area | Construction_year | Is_apartment | Property_ID | Property_certificate | Property_photos | Sale_price | Sales_status
--------+------------+-------------------+--------------+-------------+----------------------+-----------------+------------+-------------
1       | 1          | 1                 | 1            | 1           | 1                    | 1               | 1          | 1
2       | 2          | 2                 | 2            | 2           | 1                    | 2               | 2          | 2
```

## 67552f0b13602ec03b41aaf7#37

This is an online homework grading system. For student management, the system records basic information for each student, including unique student ID, name, class, phone number and email. For instructor management, the system records basic information for each instructor, including unique instructor ID, name, courses taught, phone number and email. For homework management, students can submit electronic homework online, and the system records basic information for each homework submission, including unique homework ID, homework content, submission time and grading status. After successful submission, the system notifies both the student and instructor. Instructors can download ungraded homework, score each question and provide overall feedback, then upload the graded homework back to the system. The system records grading information (scores and feedback), grading time and notifies students when their homework has been graded. Students can view their submitted homework, scores and feedback.

Schema:
  Student(Class, Email, Name, Phone, Student_ID*)  PK(Student_ID)
  Instructor(Course, Email, Instructor_ID*, Name, Phone)  PK(Instructor_ID)
  Homework(Grading_status, Homework_ID*, Homework_content, Submission_time, Submitting_student_ID)  PK(Homework_ID)  Submitting_student_ID->Student(Student_ID)

FD in Instructor: Email -> Name

Can these two rows both exist?

```
Instructor:
Course | Email | Instructor_ID | Name | Phone
-------+-------+---------------+------+------
1      | 1     | 1             | 1    | 1
2      | 1     | 2             | 2    | 2
```

## 67552f0a13602ec03b41a8aa#38

In modern enterprises, the management and evaluation of technology solutions is an important part of ensuring that technology investment generates maximum value and promotes business innovation. With the rapid development of information technology, various technology solutions (such as software tools, hardware equipment, cloud services, artificial intelligence systems, etc.) have become key means for enterprises to improve efficiency, reduce costs, and optimize products and services. However, how to effectively manage and evaluate these technology solutions to ensure that they meet business needs and achieve expected results has become a challenge for enterprises.
Therefore, enterprises need a dedicated technology solution management and evaluation system. Management of technology solutions: record and track the selection, implementation and maintenance process of various technology solutions to ensure that they can continue to meet the technology needs of the enterprise.
Evaluation of solutions: evaluate the effectiveness of various technology solutions, evaluate their cost-effectiveness, implementation progress, user feedback, etc.

Schema:
  User(Email, Gender, Name, Phone, User_ID*)  PK(User_ID)
  Technical_solution(Implementation_expected_end_date, Implementation_start_date, Solution_description, Solution_name, Status, Technical_solution_ID*)  PK(Technical_solution_ID)
  Employee(Contact_number, Email, Employee_ID*, Gender, Name)  PK(Employee_ID)
  Technical_solution_feedback(Feedback_content, Feedback_date*, Satisfaction, Technical_solution_ID*, User_ID*, User_suggestion)  PK(User_ID,Technical_solution_ID,Feedback_date)  Technical_solution_ID->Technical_solution(Technical_solution_ID); User_ID->User(User_ID)
  Technical_solution_evaluation(Employee_ID*, Evaluation_content, Evaluation_date*, Evaluation_indicators, Evaluation_results, Technical_solution_ID*)  PK(Technical_solution_ID,Employee_ID,Evaluation_date)  Employee_ID->Employee(Employee_ID); Technical_solution_ID->Technical_solution(Technical_solution_ID)

FD in Technical_solution_evaluation: Technical_solution_ID, Employee_ID -> Evaluation_indicators

Can these two rows both exist?

```
Technical_solution_evaluation:
Employee_ID | Evaluation_content | Evaluation_date | Evaluation_indicators | Evaluation_results | Technical_solution_ID
------------+--------------------+-----------------+-----------------------+--------------------+----------------------
1           | 1                  | 1               | 1                     | 1                  | 1
1           | 2                  | 2               | 2                     | 2                  | 1
```

## 67552f0a13602ec03b41aa04#39

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

FD in properties: owner_id -> description

Can these two rows both exist?

```
properties:
property_id | property_title | description | location | area | rent | images | status | created_at | updated_at | owner_id
------------+----------------+-------------+----------+------+------+--------+--------+------------+------------+---------
1           | 1              | 1           | 1        | 1    | 1    | 1      | 1      | 1          | 1          | 1
2           | 2              | 2           | 2        | 2    | 2    | 2      | 2      | 2          | 2          | 1
```

## 67552f0a13602ec03b41a8aa#40

In modern enterprises, the management and evaluation of technology solutions is an important part of ensuring that technology investment generates maximum value and promotes business innovation. With the rapid development of information technology, various technology solutions (such as software tools, hardware equipment, cloud services, artificial intelligence systems, etc.) have become key means for enterprises to improve efficiency, reduce costs, and optimize products and services. However, how to effectively manage and evaluate these technology solutions to ensure that they meet business needs and achieve expected results has become a challenge for enterprises.
Therefore, enterprises need a dedicated technology solution management and evaluation system. Management of technology solutions: record and track the selection, implementation and maintenance process of various technology solutions to ensure that they can continue to meet the technology needs of the enterprise.
Evaluation of solutions: evaluate the effectiveness of various technology solutions, evaluate their cost-effectiveness, implementation progress, user feedback, etc.

Schema:
  User(Email, Gender, Name, Phone, User_ID*)  PK(User_ID)
  Technical_solution(Implementation_expected_end_date, Implementation_start_date, Solution_description, Solution_name, Status, Technical_solution_ID*)  PK(Technical_solution_ID)
  Employee(Contact_number, Email, Employee_ID*, Gender, Name)  PK(Employee_ID)
  Technical_solution_feedback(Feedback_content, Feedback_date*, Satisfaction, Technical_solution_ID*, User_ID*, User_suggestion)  PK(User_ID,Technical_solution_ID,Feedback_date)  Technical_solution_ID->Technical_solution(Technical_solution_ID); User_ID->User(User_ID)
  Technical_solution_evaluation(Employee_ID*, Evaluation_content, Evaluation_date*, Evaluation_indicators, Evaluation_results, Technical_solution_ID*)  PK(Technical_solution_ID,Employee_ID,Evaluation_date)  Employee_ID->Employee(Employee_ID); Technical_solution_ID->Technical_solution(Technical_solution_ID)

FD in Technical_solution_feedback: Technical_solution_ID, User_ID -> Satisfaction

Can these two rows both exist?

```
Technical_solution_feedback:
Feedback_content | Feedback_date | Satisfaction | Technical_solution_ID | User_ID | User_suggestion
-----------------+---------------+--------------+-----------------------+---------+----------------
1                | 1             | 1            | 1                     | 1       | 1
2                | 2             | 2            | 1                     | 1       | 2
```

## 67552f0a13602ec03b41a91b#41

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  User(Email, Phone_Number, Platform, Registration_Time, Update_Time, User_ID*, Username)  PK(User_ID)
  Product(Creation_Time, Currency, Description, Inventory_Unit, Platform, Price, Product_ID*, Product_Name, Update_Time)  PK(Product_ID)
  Receipt(Creation_Time, Hash_Value, Receipt_Data, Receipt_ID*)  PK(Receipt_ID)
  User_Subscribed_Products(End_Date, Product_ID*, Promotional_Period, Renewal_Status, Start_Date, Subscription_Status, Subscription_Time*, Trial_Period, User_ID*, Validity_Type)  PK(User_ID,Product_ID,Subscription_Time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_Refunded_Products(Product_ID*, Refund_Amount, Refund_Date, Refund_Status, Refund_Time*, User_ID*)  PK(User_ID,Product_ID,Refund_Time)  Product_ID->Product(Product_ID); User_ID->User(User_ID)
  User_Purchased_Products(Currency, Hash_Value, Order_Number*, Product_ID*, Purchase_Platform, Purchase_Price, Purchase_Time, Receipt_ID, Refund_Status, Subscription_Status, User_ID*)  PK(User_ID,Product_ID,Order_Number)  Product_ID->Product(Product_ID); Receipt_ID->Receipt(Receipt_ID); User_ID->User(User_ID)

FD in User_Subscribed_Products: User_ID, Product_ID -> Trial_Period

Can these two rows both exist?

```
User_Subscribed_Products:
End_Date | Product_ID | Promotional_Period | Renewal_Status | Start_Date | Subscription_Status | Subscription_Time | Trial_Period | User_ID | Validity_Type
---------+------------+--------------------+----------------+------------+---------------------+-------------------+--------------+---------+--------------
1        | 1          | 1                  | 1              | 1          | 1                   | 1                 | 1            | 1       | 1
2        | 1          | 2                  | 2              | 2          | 2                   | 2                 | 2            | 1       | 2
```

## 67552f0a13602ec03b41a91b#42

The system is used to manage users' digital product purchases, subscriptions, and refunds across multiple platforms (such as Android and iOS), primarily for digital content and service payment, subscription management, and financial tracking. The system is able to manage user information, storing user ID, username, email, phone number, registration time, and device platform. The system includes management of purchase records, including order number, purchase date, price, currency, and other details; management of receipts, containing receipt vouchers, data, and hash values for each purchase; and product management, supporting product inventory units, prices, and currencies for different platforms (Android and iOS). At the same time, the system also handles refunds, trial periods, promotional periods, subscription validity and its cycle types, ensuring accurate tracking of each user's purchase and subscription status. In addition, it supports cross-platform and sandbox environment purchase records and manages renewals and changes by associating purchase records, ensuring data consistency and integrity.


Schema:
  users(user_id*, username, email, phone_number, registration_time, device_platform)  PK(user_id)
  products(product_id*, platform*, inventory_unit, price, currency)  PK(product_id,platform)
  purchases(order_number*, user_id, product_id, purchase_date, price, currency, platform, is_sandbox)  PK(order_number)  user_id->users(user_id); product_id,platform->products(product_id,platform)
  receipts(order_number*, receipt_voucher, receipt_data, hash_value)  PK(order_number)  order_number->purchases(order_number)
  subscriptions(user_id*, product_id*, order_number*, start_date, end_date, cycle_type, is_trial, is_promotional)  PK(user_id,product_id,order_number)  user_id->users(user_id); order_number->purchases(order_number)
  refunds(refund_id*, order_number, refund_date, amount, currency)  PK(refund_id)  order_number->purchases(order_number)

FD in users: username -> email

Can these two rows both exist?

```
users:
user_id | username | email | phone_number | registration_time | device_platform
--------+----------+-------+--------------+-------------------+----------------
1       | 1        | 1     | 1            | 1                 | 1
2       | 1        | 2     | 2            | 2                 | 2
```

## 67552f0b13602ec03b41aab6#43

This is an online bookstore backend database system. For member management, the system records basic information for each member, including unique member ID, username, password, name, address, postal code, phone number, consumption amount and points. For book management, the system records basic information for each book, including unique book ID, category name, book title, author, publisher, publication date, ISBN and price. For order management, the system records basic information for each order, including unique order ID, member username, sales amount, order date and shipping date, where the order date cannot be later than the shipping date. Each order can contain multiple books, and the system needs to record the purchase quantity for each book.

Schema:
  Member(Address, Consumption_amount, Member_ID*, Name, Password, Phone, Points, Postal_code, Username)  PK(Member_ID)
  Book(Author, Book_title, Category_name, ISBN*, Price, Publication_date, Publisher)  PK(ISBN)
  Order(Member_ID, Order_ID*, Order_date, Sales_amount, Shipping_date)  PK(Order_ID)  Member_ID->Member(Member_ID)
  Purchase(ISBN*, Order_ID*, Quantity)  PK(Order_ID,ISBN)  ISBN->Book(ISBN); Order_ID->Order(Order_ID)

FD in Purchase: Order_ID -> Quantity

Can these two rows both exist?

```
Purchase:
ISBN | Order_ID | Quantity
-----+----------+---------
1    | 1        | 1
2    | 1        | 2
```

## 67552f0a13602ec03b41aa04#44

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

FD in properties: owner_id -> property_title

Can these two rows both exist?

```
properties:
property_id | property_title | description | location | area | rent | images | status | created_at | updated_at | owner_id
------------+----------------+-------------+----------+------+------+--------+--------+------------+------------+---------
1           | 1              | 1           | 1        | 1    | 1    | 1      | 1      | 1          | 1          | 1
2           | 2              | 2           | 2        | 2    | 2    | 2      | 2      | 2          | 2          | 1
```

## 67552f0b13602ec03b41aab6#45

This is an online bookstore backend database system. For member management, the system records basic information for each member, including unique member ID, username, password, name, address, postal code, phone number, consumption amount and points. For book management, the system records basic information for each book, including unique book ID, category name, book title, author, publisher, publication date, ISBN and price. For order management, the system records basic information for each order, including unique order ID, member username, sales amount, order date and shipping date, where the order date cannot be later than the shipping date. Each order can contain multiple books, and the system needs to record the purchase quantity for each book.

Schema:
  Member(member_id*, username, password, name, address, postal_code, phone_number, consumption_amount, points)  PK(member_id)
  Book(book_id*, category_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id)
  Order(order_id*, member_username, sales_amount, order_date, shipping_date)  PK(order_id)
  OrderItem(order_id*, book_id*, purchase_quantity)  PK(order_id,book_id)  order_id->Order(order_id); book_id->Book(book_id)

FD in Book: isbn -> book_title

Can these two rows both exist?

```
Book:
book_id | category_name | book_title | author | publisher | publication_date | isbn | price
--------+---------------+------------+--------+-----------+------------------+------+------
1       | 1             | 1          | 1      | 1         | 1                | 1    | 1
2       | 2             | 2          | 2      | 2         | 2                | 1    | 2
```

## 67552f0a13602ec03b41a878#46

Supply Chain Management System
The main function of the supply chain management system is to manage procurement, material supply, and production processes between suppliers and companies. The system supports the input of supplier and company information, material management, procurement application handling, and records detailed data for each material production. The specific business description is as follows:

Supplier Management:
The system can manage the basic information of multiple suppliers, including supplier name, address, phone number, fax number, tax ID, etc. Each supplier is categorized based on the region and country they are located in, ensuring that the supplier’s geographical and business background is clearly identified.
The system also records information about the materials produced by suppliers, including material type, production time, production quantity, etc., helping the company understand the production capacity and material supply situation of each supplier.

Company Management:
The system supports recording company information, including company name, address, phone number, email, tax ID, ERP system identifier, etc. The management of company information ensures that procurement and supply chain operations are carried out according to company standards and supports management of companies in different regions and countries.
The company can also manage procurement applications through the system, ensuring that the types, quantities, and delivery times of requested materials meet the company’s production planning needs.

Material Management:
The system can manage basic information about all materials, including material type, name, description, unit, etc. The management of material information helps the company clearly understand the specifications, usage, and inventory levels of each material.
The relationships between materials and suppliers will also be established in the system to track materials produced by different suppliers and their production quantities.

Procurement Application Management:
The system can record internal procurement applications within the company, including material ID, application time, application quantity, remarks, etc., ensuring the rationality of each material request and enabling effective tracking of the procurement process.
The procurement application form is linked with material information, allowing timely adjustments in procurement when demand increases or production plans change, ensuring that production does not halt due to material shortages.

Region and Country Management:
The system supports management of different regions and countries, including region names and country codes and names. Through this information, the system can manage the distribution of suppliers, companies, and materials based on geographical location, improving the optimization ability of the supply chain.
In summary, this supply chain management system helps the company manage the entire procurement and material supply process by recording data on suppliers, materials, procurement applications, and more, optimizing supply chain operations and ensuring that each material procurement and production process is efficient and traceable.

Schema:
  Material(Description, Material_ID*, Name, Type, Unit)  PK(Material_ID)
  Region(Region_ID*, Region_Name)  PK(Region_ID)
  Country(Country_Code, Country_ID*, Country_Name)  PK(Country_ID)
  Procurement_Application(Application_Quantity, Application_Time, Material_ID, Procurement_Application_ID*, Remarks)  PK(Procurement_Application_ID)  Material_ID->Material(Material_ID)
  Supplier(Address, Country_ID, Fax, Name, Phone, Region_ID, Supplier_ID*, Tax_ID)  PK(Supplier_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Company(Activation_Time, Address, Company_ID*, Country_ID, Creation_Time, ERP_System_Identifier, Email, Name, Password, Phone, Region_ID, Security_Answer, Security_Question, Status, Tax_ID, Update_Time, Username, VAT_Registration_Number)  PK(Company_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Supplier_Production_Material(Material_ID*, Production_Quantity, Production_Time*, Remarks, Supplier_ID*)  PK(Material_ID,Supplier_ID,Production_Time)  Material_ID->Material(Material_ID); Supplier_ID->Supplier(Supplier_ID)

FD in Supplier: Tax_ID -> Name

Can these two rows both exist?

```
Supplier:
Address | Country_ID | Fax | Name | Phone | Region_ID | Supplier_ID | Tax_ID
--------+------------+-----+------+-------+-----------+-------------+-------
1       | 1          | 1   | 1    | 1     | 1         | 1           | 1
2       | 2          | 2   | 2    | 2     | 2         | 2           | 1
```

## 67552f0b13602ec03b41aa19#47

Course Selection System primarily targets students and teachers, providing functions such as course selection, viewing course information, managing student and teacher information, etc. The specific requirements are as follows:
1.Student Information Management: Students need to register and log into the system, providing their student ID, name, gender, department, age, enrollment date, major, and login password. Students can view their personal information.
2.Teacher Information Management: Teachers need to register and log into the system, providing their employee ID, name, gender, password, title, department, and course ID. Teachers can view their personal information.
3.Course Information Management: The system should contain a course table, recording course ID, course name, prerequisite course ID, and credits. Both students and teachers can view course information.
4.Course Selection: After logging in, students can select courses, recording their student ID, course ID, and grades. Students can view their course selection status.
5.Teaching Information Management: Teachers can record the course ID they teach, the teaching location, and the class time. Students can view the teaching information of teachers.
6.Student Timetable Management: The system should record the student’s ID, selected course IDs, class times, and locations to generate a student timetable. Students can view their timetable.

Schema:
  Student(student_id*, name, gender, department, age, enrollment_date, major, password)  PK(student_id)
  Teacher(employee_id*, name, gender, password, title, department, course_id)  PK(employee_id)  course_id->Course(course_id)
  Course(course_id*, course_name, prerequisite_course_id, credits)  PK(course_id)  prerequisite_course_id->Course(course_id)
  CourseSelection(student_id*, course_id*, grade)  PK(student_id,course_id)  student_id->Student(student_id); course_id->Course(course_id)
  TeachingInfo(course_id*, teaching_location, class_time)  PK(course_id)  course_id->Course(course_id)
  Timetable(student_id*, course_id*, class_time, location)  PK(student_id,course_id)  student_id->Student(student_id); course_id->Course(course_id)

FD in Teacher: course_id -> title

Can these two rows both exist?

```
Teacher:
employee_id | name | gender | password | title | department | course_id
------------+------+--------+----------+-------+------------+----------
1           | 1    | 1      | 1        | 1     | 1          | 1
2           | 2    | 2      | 2        | 2     | 2          | 1
```

## 67552f0b13602ec03b41aa5a#48

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

Schema:
  User(user_id*, username, password, phone_number, associated_unit, role)  PK(user_id)
  FinancialDocument(document_id*, document_title, document_number, issuing_unit, issue_date, document_category, document_level, validity_status, remarks, document_content, attachment_path)  PK(document_id)
  DocumentOperation(document_id*, operator_id*, operation_time*, operation_type)  PK(document_id,operator_id,operation_time)  document_id->FinancialDocument(document_id); operator_id->User(user_id)
  Notification(notification_id*, publisher_id, notification_content, issue_date, notification_status)  PK(notification_id)  publisher_id->User(user_id)
  SystemConfiguration(config_id*, system_name, database_directory, data_type, file_upload_directory)  PK(config_id)

FD in FinancialDocument: document_number -> attachment_path

Can these two rows both exist?

```
FinancialDocument:
document_id | document_title | document_number | issuing_unit | issue_date | document_category | document_level | validity_status | remarks | document_content | attachment_path
------------+----------------+-----------------+--------------+------------+-------------------+----------------+-----------------+---------+------------------+----------------
1           | 1              | 1               | 1            | 1          | 1                 | 1              | 1               | 1       | 1                | 1
2           | 2              | 1               | 2            | 2          | 2                 | 2              | 2               | 2       | 2                | 2
```

## 67552f0b13602ec03b41ab03#49

Business Requirements:
1.Customer: Each customer needs to record their basic information, including customer ID, name, ID number, and contact phone number.
2.Account: Each customer can have multiple accounts. Each account needs to record the account number, the customer ID associated with the account, and the account balance.
3.Transaction: Each account can perform multiple transactions. Each transaction record needs to contain a transaction ID, the associated account number, transaction type (such as deposit, withdrawal, etc.), transaction amount, transaction time, and transaction status. Each account can have multiple transactions, recording every transaction for each account.

Schema:
  Customer(Contact_Phone, Customer_ID*, ID_Number, Name)  PK(Customer_ID)
  Account(Account_Number*, Balance, Customer_ID)  PK(Account_Number)  Customer_ID->Customer(Customer_ID)
  Transaction(Account_Number, Transaction_Amount, Transaction_ID*, Transaction_Status, Transaction_Time, Transaction_Type)  PK(Transaction_ID)  Account_Number->Account(Account_Number)

FD in Customer: Contact_Phone -> ID_Number

Can these two rows both exist?

```
Customer:
Contact_Phone | Customer_ID | ID_Number | Name
--------------+-------------+-----------+-----
1             | 1           | 1         | 1
1             | 2           | 2         | 2
```

## 67552f0a13602ec03b41a8f5#50

Academic administration system business requirement description: The school has multiple colleges, each with a college name, college location, total number of staff, and total number of students. Each college consists of multiple students and teachers. Each student has a Student ID, name, gender, date of birth, age, telephone, registration time, and associated college ID. Each teacher has a Teacher ID, gender, name, age, contact information, title, and associated college ID. The school offers multiple courses, each with a Course ID, name, credit number, teaching Teacher ID, course summary, class hours, and classroom. Students can enroll in multiple courses, and each enrollment requires recording the Student ID, Course ID, enrollment time, and course grade.

Schema:
  College(College_ID*, College_Location, College_Name, Total_Number_of_Staff, Total_Number_of_Students)  PK(College_ID)
  Student(Age, Associated_College_ID, Date_of_Birth, Gender, Name, Registration_Time, Student_ID*, Telephone)  PK(Student_ID)  Associated_College_ID->College(College_ID)
  Teacher(Age, Associated_College_ID, Contact_Information, Gender, Name, Teacher_ID*, Title)  PK(Teacher_ID)  Associated_College_ID->College(College_ID)
  Course(Class_Hours, Classroom, Course_ID*, Course_Summary, Credit_Number, Name, Teaching_Teacher_ID)  PK(Course_ID)  Teaching_Teacher_ID->Teacher(Teacher_ID)
  Course_Enrollment_and_Grade(Course_Grade, Course_ID*, Enrollment_Time*, Student_ID*)  PK(Student_ID,Course_ID,Enrollment_Time)  Course_ID->Course(Course_ID); Student_ID->Student(Student_ID)

FD in Course_Enrollment_and_Grade: Course_ID, Student_ID -> Enrollment_Time

Can these two rows both exist?

```
Course_Enrollment_and_Grade:
Course_Grade | Course_ID | Enrollment_Time | Student_ID
-------------+-----------+-----------------+-----------
1            | 1         | 1               | 1
2            | 1         | 2               | 1
```

## 67552f0a13602ec03b41a878#51

Supply Chain Management System
The main function of the supply chain management system is to manage procurement, material supply, and production processes between suppliers and companies. The system supports the input of supplier and company information, material management, procurement application handling, and records detailed data for each material production. The specific business description is as follows:

Supplier Management:
The system can manage the basic information of multiple suppliers, including supplier name, address, phone number, fax number, tax ID, etc. Each supplier is categorized based on the region and country they are located in, ensuring that the supplier’s geographical and business background is clearly identified.
The system also records information about the materials produced by suppliers, including material type, production time, production quantity, etc., helping the company understand the production capacity and material supply situation of each supplier.

Company Management:
The system supports recording company information, including company name, address, phone number, email, tax ID, ERP system identifier, etc. The management of company information ensures that procurement and supply chain operations are carried out according to company standards and supports management of companies in different regions and countries.
The company can also manage procurement applications through the system, ensuring that the types, quantities, and delivery times of requested materials meet the company’s production planning needs.

Material Management:
The system can manage basic information about all materials, including material type, name, description, unit, etc. The management of material information helps the company clearly understand the specifications, usage, and inventory levels of each material.
The relationships between materials and suppliers will also be established in the system to track materials produced by different suppliers and their production quantities.

Procurement Application Management:
The system can record internal procurement applications within the company, including material ID, application time, application quantity, remarks, etc., ensuring the rationality of each material request and enabling effective tracking of the procurement process.
The procurement application form is linked with material information, allowing timely adjustments in procurement when demand increases or production plans change, ensuring that production does not halt due to material shortages.

Region and Country Management:
The system supports management of different regions and countries, including region names and country codes and names. Through this information, the system can manage the distribution of suppliers, companies, and materials based on geographical location, improving the optimization ability of the supply chain.
In summary, this supply chain management system helps the company manage the entire procurement and material supply process by recording data on suppliers, materials, procurement applications, and more, optimizing supply chain operations and ensuring that each material procurement and production process is efficient and traceable.

Schema:
  Material(Description, Material_ID*, Name, Type, Unit)  PK(Material_ID)
  Region(Region_ID*, Region_Name)  PK(Region_ID)
  Country(Country_Code, Country_ID*, Country_Name)  PK(Country_ID)
  Procurement_Application(Application_Quantity, Application_Time, Material_ID, Procurement_Application_ID*, Remarks)  PK(Procurement_Application_ID)  Material_ID->Material(Material_ID)
  Supplier(Address, Country_ID, Fax, Name, Phone, Region_ID, Supplier_ID*, Tax_ID)  PK(Supplier_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Company(Activation_Time, Address, Company_ID*, Country_ID, Creation_Time, ERP_System_Identifier, Email, Name, Password, Phone, Region_ID, Security_Answer, Security_Question, Status, Tax_ID, Update_Time, Username, VAT_Registration_Number)  PK(Company_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Supplier_Production_Material(Material_ID*, Production_Quantity, Production_Time*, Remarks, Supplier_ID*)  PK(Material_ID,Supplier_ID,Production_Time)  Material_ID->Material(Material_ID); Supplier_ID->Supplier(Supplier_ID)

FD in Company: Tax_ID -> ERP_System_Identifier

Can these two rows both exist?

```
Company:
Activation_Time | Address | Company_ID | Country_ID | Creation_Time | ERP_System_Identifier | Email | Name | Password | Phone | Region_ID | Security_Answer | Security_Question | Status | Tax_ID | Update_Time | Username | VAT_Registration_Number
----------------+---------+------------+------------+---------------+-----------------------+-------+------+----------+-------+-----------+-----------------+-------------------+--------+--------+-------------+----------+------------------------
1               | 1       | 1          | 1          | 1             | 1                     | 1     | 1    | 1        | 1     | 1         | 1               | 1                 | 1      | 1      | 1           | 1        | 1
2               | 2       | 2          | 2          | 2             | 2                     | 2     | 2    | 2        | 2     | 2         | 2               | 2                 | 2      | 1      | 2           | 2        | 2
```

## 67552f0a13602ec03b41a8c0#52

This is an email marketing system for managing user accounts, email campaigns, mailing lists, subscriber relationships, and campaign message status. For user management, the system manages user account information, including name, email address, and account status, supporting account creation, deletion, and status updates. For email campaign management, the system supports creating and managing email campaigns, including campaign subject, content, status, and scheduled sending time. Campaigns can be associated with multiple mailing lists, and the system supports campaign planning, sending, cancellation, and failure status management. For mailing list management, the system supports creating and managing mailing lists, including list name and status, with each list being associated with a user account, supporting list creation, deletion, and status updates. For subscriber management, the system manages subscriber information, including name, email address, and subscription status, with each subscriber being associated with a user account, supporting subscriber creation, deletion, unsubscription, and status updates. For subscription relationship management, the system manages relationships between subscribers and mailing lists, supporting subscription relationship creation and deletion. For message status management, the system records creation time and message status for each subscriber in each email campaign, supporting message pending, sent, cancelled, and failed status management.

Schema:
  users(user_id*, name, email_address, account_status)  PK(user_id)
  mailing_lists(list_id*, list_name, list_status, owner_user_id)  PK(list_id)  owner_user_id->users(user_id)
  campaigns(campaign_id*, subject, content, campaign_status, scheduled_time)  PK(campaign_id)
  subscribers(subscriber_id*, name, email_address, subscription_status, owner_user_id)  PK(subscriber_id)  owner_user_id->users(user_id)
  list_subscriptions(subscriber_id*, list_id*)  PK(subscriber_id,list_id)  subscriber_id->subscribers(subscriber_id); list_id->mailing_lists(list_id)
  campaign_messages(campaign_id*, subscriber_id*, creation_time, message_status)  PK(campaign_id,subscriber_id)  campaign_id->campaigns(campaign_id); subscriber_id->subscribers(subscriber_id)
  campaign_list_associations(campaign_id*, list_id*)  PK(campaign_id,list_id)  campaign_id->campaigns(campaign_id); list_id->mailing_lists(list_id)

FD in mailing_lists: owner_user_id -> list_status

Can these two rows both exist?

```
mailing_lists:
list_id | list_name | list_status | owner_user_id
--------+-----------+-------------+--------------
1       | 1         | 1           | 1
2       | 2         | 2           | 1
```

## 67552f0a13602ec03b41a8aa#53

In modern enterprises, the management and evaluation of technology solutions is an important part of ensuring that technology investment generates maximum value and promotes business innovation. With the rapid development of information technology, various technology solutions (such as software tools, hardware equipment, cloud services, artificial intelligence systems, etc.) have become key means for enterprises to improve efficiency, reduce costs, and optimize products and services. However, how to effectively manage and evaluate these technology solutions to ensure that they meet business needs and achieve expected results has become a challenge for enterprises.
Therefore, enterprises need a dedicated technology solution management and evaluation system. Management of technology solutions: record and track the selection, implementation and maintenance process of various technology solutions to ensure that they can continue to meet the technology needs of the enterprise.
Evaluation of solutions: evaluate the effectiveness of various technology solutions, evaluate their cost-effectiveness, implementation progress, user feedback, etc.

Schema:
  User(Email, Gender, Name, Phone, User_ID*)  PK(User_ID)
  Technical_solution(Implementation_expected_end_date, Implementation_start_date, Solution_description, Solution_name, Status, Technical_solution_ID*)  PK(Technical_solution_ID)
  Employee(Contact_number, Email, Employee_ID*, Gender, Name)  PK(Employee_ID)
  Technical_solution_feedback(Feedback_content, Feedback_date*, Satisfaction, Technical_solution_ID*, User_ID*, User_suggestion)  PK(User_ID,Technical_solution_ID,Feedback_date)  Technical_solution_ID->Technical_solution(Technical_solution_ID); User_ID->User(User_ID)
  Technical_solution_evaluation(Employee_ID*, Evaluation_content, Evaluation_date*, Evaluation_indicators, Evaluation_results, Technical_solution_ID*)  PK(Technical_solution_ID,Employee_ID,Evaluation_date)  Employee_ID->Employee(Employee_ID); Technical_solution_ID->Technical_solution(Technical_solution_ID)

FD in Technical_solution_evaluation: Technical_solution_ID, Employee_ID -> Evaluation_results

Can these two rows both exist?

```
Technical_solution_evaluation:
Employee_ID | Evaluation_content | Evaluation_date | Evaluation_indicators | Evaluation_results | Technical_solution_ID
------------+--------------------+-----------------+-----------------------+--------------------+----------------------
1           | 1                  | 1               | 1                     | 1                  | 1
1           | 2                  | 2               | 2                     | 2                  | 1
```

## 67552f0a13602ec03b41aa04#54

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

FD in properties: owner_id -> rent

Can these two rows both exist?

```
properties:
property_id | property_title | description | location | area | rent | images | status | created_at | updated_at | owner_id
------------+----------------+-------------+----------+------+------+--------+--------+------------+------------+---------
1           | 1              | 1           | 1        | 1    | 1    | 1      | 1      | 1          | 1          | 1
2           | 2              | 2           | 2        | 2    | 2    | 2      | 2      | 2          | 2          | 1
```

## 67552f0a13602ec03b41a9d0#55

The system depicts a bank savings system

Main functions of the system
1 Customer management: including basic information of customers, such as name, address, phone number, ID number, etc.
2 Savings bank management: including basic information of savings banks, such as name, address, phone number, etc.
3 Deposit and withdrawal management: record customer deposit and withdrawal information, including deposit and withdrawal amount, expiration date, password, interest rate, type, etc.

Schema:
  Customer(Address, Identity_Card_Number*, Name, Phone_Number)  PK(Identity_Card_Number)
  Savings_Institution(Address, Name, Phone_Number, Savings_Institution_ID*)  PK(Savings_Institution_ID)
  Transaction_Record(Identity_Card_Number*, Interest_Rate, Maturity_Date, Password, Savings_Institution_ID*, Transaction_Amount, Transaction_Time*, Type)  PK(Identity_Card_Number,Savings_Institution_ID,Transaction_Time)  Identity_Card_Number->Customer(Identity_Card_Number); Savings_Institution_ID->Savings_Institution(Savings_Institution_ID)

FD in Transaction_Record: Identity_Card_Number, Savings_Institution_ID -> Password

Can these two rows both exist?

```
Transaction_Record:
Identity_Card_Number | Interest_Rate | Maturity_Date | Password | Savings_Institution_ID | Transaction_Amount | Transaction_Time | Type
---------------------+---------------+---------------+----------+------------------------+--------------------+------------------+-----
1                    | 1             | 1             | 1        | 1                      | 1                  | 1                | 1
1                    | 2             | 2             | 2        | 1                      | 2                  | 2                | 2
```

## 67552f0b13602ec03b41aab6#56

This is an online bookstore backend database system. For member management, the system records basic information for each member, including unique member ID, username, password, name, address, postal code, phone number, consumption amount and points. For book management, the system records basic information for each book, including unique book ID, category name, book title, author, publisher, publication date, ISBN and price. For order management, the system records basic information for each order, including unique order ID, member username, sales amount, order date and shipping date, where the order date cannot be later than the shipping date. Each order can contain multiple books, and the system needs to record the purchase quantity for each book.

Schema:
  Member(member_id*, username, password, name, address, postal_code, phone_number, consumption_amount, points)  PK(member_id)
  Book(book_id*, category_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id)
  Order(order_id*, member_username, sales_amount, order_date, shipping_date)  PK(order_id)
  OrderItem(order_id*, book_id*, purchase_quantity)  PK(order_id,book_id)  order_id->Order(order_id); book_id->Book(book_id)

FD in Book: isbn -> price

Can these two rows both exist?

```
Book:
book_id | category_name | book_title | author | publisher | publication_date | isbn | price
--------+---------------+------------+--------+-----------+------------------+------+------
1       | 1             | 1          | 1      | 1         | 1                | 1    | 1
2       | 2             | 2          | 2      | 2         | 2                | 1    | 2
```

## 67552f0a13602ec03b41a94a#57

The following describes the database business requirements for a social networking management system: It is used to manage the follow and fan relationships among users. The system supports interactions among users, recording each user's following and follower information, including the creation and update times for each follow relationship. Each user can follow other users and be followed by other users. The management of follow relationships ensures that a user cannot follow themselves and avoids duplicate followings. Users can query their list of followers and the list of users they are following. They can also access recommended content or suggestions for new users. Through follow relationships, the system can push dynamic updates to users, showcasing the content they follow or the activities of other users. Additionally, the system supports statistics on the number of followers and the number of followed users, providing data support for social interaction and user relationship analysis.


Schema:
  User(Email, Password, Phone, Registration_Time, User_ID*, Username)  PK(User_ID)
  User_Follow(Follow_Time, Followed_ID*, Follower_ID*)  PK(Follower_ID,Followed_ID)  Followed_ID->User(User_ID); Follower_ID->User(User_ID)
  User_Post(Post_Content, Post_ID*, Post_Time, User_ID)  PK(Post_ID)  User_ID->User(User_ID)

FD in User: Email -> Registration_Time

Can these two rows both exist?

```
User:
Email | Password | Phone | Registration_Time | User_ID | Username
------+----------+-------+-------------------+---------+---------
1     | 1        | 1     | 1                 | 1       | 1
1     | 2        | 2     | 2                 | 2       | 2
```

## 67552f0a13602ec03b41a878#58

Supply Chain Management System
The main function of the supply chain management system is to manage procurement, material supply, and production processes between suppliers and companies. The system supports the input of supplier and company information, material management, procurement application handling, and records detailed data for each material production. The specific business description is as follows:

Supplier Management:
The system can manage the basic information of multiple suppliers, including supplier name, address, phone number, fax number, tax ID, etc. Each supplier is categorized based on the region and country they are located in, ensuring that the supplier’s geographical and business background is clearly identified.
The system also records information about the materials produced by suppliers, including material type, production time, production quantity, etc., helping the company understand the production capacity and material supply situation of each supplier.

Company Management:
The system supports recording company information, including company name, address, phone number, email, tax ID, ERP system identifier, etc. The management of company information ensures that procurement and supply chain operations are carried out according to company standards and supports management of companies in different regions and countries.
The company can also manage procurement applications through the system, ensuring that the types, quantities, and delivery times of requested materials meet the company’s production planning needs.

Material Management:
The system can manage basic information about all materials, including material type, name, description, unit, etc. The management of material information helps the company clearly understand the specifications, usage, and inventory levels of each material.
The relationships between materials and suppliers will also be established in the system to track materials produced by different suppliers and their production quantities.

Procurement Application Management:
The system can record internal procurement applications within the company, including material ID, application time, application quantity, remarks, etc., ensuring the rationality of each material request and enabling effective tracking of the procurement process.
The procurement application form is linked with material information, allowing timely adjustments in procurement when demand increases or production plans change, ensuring that production does not halt due to material shortages.

Region and Country Management:
The system supports management of different regions and countries, including region names and country codes and names. Through this information, the system can manage the distribution of suppliers, companies, and materials based on geographical location, improving the optimization ability of the supply chain.
In summary, this supply chain management system helps the company manage the entire procurement and material supply process by recording data on suppliers, materials, procurement applications, and more, optimizing supply chain operations and ensuring that each material procurement and production process is efficient and traceable.

Schema:
  Material(Description, Material_ID*, Name, Type, Unit)  PK(Material_ID)
  Region(Region_ID*, Region_Name)  PK(Region_ID)
  Country(Country_Code, Country_ID*, Country_Name)  PK(Country_ID)
  Procurement_Application(Application_Quantity, Application_Time, Material_ID, Procurement_Application_ID*, Remarks)  PK(Procurement_Application_ID)  Material_ID->Material(Material_ID)
  Supplier(Address, Country_ID, Fax, Name, Phone, Region_ID, Supplier_ID*, Tax_ID)  PK(Supplier_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Company(Activation_Time, Address, Company_ID*, Country_ID, Creation_Time, ERP_System_Identifier, Email, Name, Password, Phone, Region_ID, Security_Answer, Security_Question, Status, Tax_ID, Update_Time, Username, VAT_Registration_Number)  PK(Company_ID)  Country_ID->Country(Country_ID); Region_ID->Region(Region_ID)
  Supplier_Production_Material(Material_ID*, Production_Quantity, Production_Time*, Remarks, Supplier_ID*)  PK(Material_ID,Supplier_ID,Production_Time)  Material_ID->Material(Material_ID); Supplier_ID->Supplier(Supplier_ID)

FD in Supplier: Tax_ID -> Phone

Can these two rows both exist?

```
Supplier:
Address | Country_ID | Fax | Name | Phone | Region_ID | Supplier_ID | Tax_ID
--------+------------+-----+------+-------+-----------+-------------+-------
1       | 1          | 1   | 1    | 1     | 1         | 1           | 1
2       | 2          | 2   | 2    | 2     | 2         | 2           | 1
```

## 67552f0b13602ec03b41aaf7#59

This is an online homework grading system. For student management, the system records basic information for each student, including unique student ID, name, class, phone number and email. For instructor management, the system records basic information for each instructor, including unique instructor ID, name, courses taught, phone number and email. For homework management, students can submit electronic homework online, and the system records basic information for each homework submission, including unique homework ID, homework content, submission time and grading status. After successful submission, the system notifies both the student and instructor. Instructors can download ungraded homework, score each question and provide overall feedback, then upload the graded homework back to the system. The system records grading information (scores and feedback), grading time and notifies students when their homework has been graded. Students can view their submitted homework, scores and feedback.

Schema:
  Student(Class, Email, Name, Phone, Student_ID*)  PK(Student_ID)
  Instructor(Course, Email, Instructor_ID*, Name, Phone)  PK(Instructor_ID)
  Homework(Grading_status, Homework_ID*, Homework_content, Submission_time, Submitting_student_ID)  PK(Homework_ID)  Submitting_student_ID->Student(Student_ID)

FD in Instructor: Email -> Phone

Can these two rows both exist?

```
Instructor:
Course | Email | Instructor_ID | Name | Phone
-------+-------+---------------+------+------
1      | 1     | 1             | 1    | 1
2      | 1     | 2             | 2    | 2
```
