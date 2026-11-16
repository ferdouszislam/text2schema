# T70 pack: 12 tuning items, seed 70

## 67552f0a13602ec03b41a80c (metric: pass)

The business requirements description for the book management system are as follows:  
For books, it is necessary to record key information for each book, such as the unique identifier BookID, title (Title), International Standard Book Number (ISBN), publication date (PublicationDate), and category (Category).  
An author can write many books, and for authors, the system needs to store AuthorID, name (Name), email (Email), and phone number (Phone).  
Additionally, an editor can edit multiple books, and the editor's information includes EditorID, name (Name), email (Email), and phone number (Phone).  
The system aims to achieve effective management of books, authors, editors, and the relationships between them.

Schema:
  Book(BookID*, Title, ISBN, PublicationDate, Category)  PK(BookID)
  Author(AuthorID*, Name, Email, Phone)  PK(AuthorID)
  Editor(EditorID*, Name, Email, Phone)  PK(EditorID)
  Book_Author(BookID*, AuthorID*)  PK(BookID,AuthorID)  BookID->Book(BookID); AuthorID->Author(AuthorID)
  Book_Editor(BookID*, EditorID*)  PK(BookID,EditorID)  BookID->Book(BookID); EditorID->Editor(EditorID)

Entries:
- #0 Store Book. "For books, it is necessary to record key information for each book" @ Book => ok
- #1 Book has the field Title. "title (Title)" @ Book.Title => ok
- #2 Book has the field ISBN. "International Standard Book Number (ISBN)" @ Book.ISBN => ok
- #3 Book has the field PublicationDate. "publication date (PublicationDate)" @ Book.PublicationDate => ok
- #4 Book has the field Category. "category (Category)" @ Book.Category => ok
- #5 Store Author. "An author can write many books" @ Author => ok
- #6 Author has the field Name. "name (Name)" @ Author.Name => ok
- #7 Author has the field Email. "email (Email)" @ Author.Email => ok
- #8 Author has the field Phone. "phone number (Phone)" @ Author.Phone => ok
- #9 Store Editor. "an editor can edit multiple books" @ Editor => ok
- #10 Editor has the field Name. "name (Name)" @ Editor.Name => ok
- #11 Editor has the field Email. "email (Email)" @ Editor.Email => ok
- #12 Editor has the field Phone. "phone number (Phone)" @ Editor.Phone => ok
- #13 Each Book has one Author. "An author can write many books" @ Book_Author.AuthorID => ok
- #14 Each Book has one Editor. "an editor can edit multiple books" @ Book_Editor.EditorID => ok

## 67552f0a13602ec03b41a8ad (metric: pass)

Business Requirements Description:
This database is for an HR (Human Resources) Management System used within an organization. The system can:
1.Manage Department Information: Add, delete, and modify department details, including department ID, name, and description.
2.Manage Role Information: Add, delete, and modify roles within departments, including role name and salary. Each department can have multiple roles, and each role can exist in multiple departments.
3.Manage Employee Information: Add, delete, and modify employee details. The system can query an employee list with detailed information, including name, role, actual salary, and department.
4.Salary Management: Manage and modify employee salary information, including salary amount and leave status.

Schema:
  Department(department_id*, name, description)  PK(department_id)
  Role(role_name*, salary)  PK(role_name)
  Employee(employee_id*, name, actual_salary, leave_status)  PK(employee_id)
  Department_Role(department_id*, role_name*)  PK(department_id,role_name)  department_id->Department(department_id); role_name->Role(role_name)
  Employee_Role(employee_id*, role_name*, department_id*)  PK(employee_id,role_name,department_id)  employee_id->Employee(employee_id); role_name->Role(role_name); department_id->Department(department_id)

Entries:
- #0 Store Department. "department details, including department ID, name, and description" @ Department => ok
- #1 Store Role. "roles within departments, including role name and salary" @ Role => ok
- #2 Store Employee. "employee details ... including name, role, actual salary, and department" @ Employee => ok
- #3 Department has the field name. "including ... name, and description" @ Department.name => ok
- #4 Department has the field description. "including ... name, and description" @ Department.description => ok
- #5 Role has the field name. "including role name and salary" @ Role.role_name => ok
- #6 Role has the field salary. "including role name and salary" @ Role.salary => ok
- #7 Employee has the field name. "including name, role, actual salary, and department" @ Employee.name => ok
- #8 Employee has the field actual salary. "including name, role, actual salary, and department" @ Employee.actual_salary => ok
- #9 Employee has the field leave status. "including salary amount and leave status" @ Employee.leave_status => ok
- #10 Each Employee has one Department. "employee details ... including ... department" @ Employee_Role.department_id => ok
- #11 Each Employee has one Role. "employee details ... including name, role, actual salary" @ Employee_Role.role_name => ok
- #12 One Department can have many Role, and one Role many Department. "Each department can have multiple roles, and each role can exist in multiple departments" @ Department_Role.department_id || Department_Role.role_name => ok

## 67552f0b13602ec03b41aab9 (metric: fail)

System: Parking lot management system

Description of required functions:
1. Parking space management:
The system queries available parking spaces, and when a vehicle enters, it marks the parking space as occupied.
When a vehicle exits from the exit, it marks the parking space as empty.

2. Parking space owner management:
The system needs to record the information of certain car owners who have purchased parking spaces, including their license plate number, name, and contact information.

Schema:
  parking_space(space_id*, is_occupied, owner_name, license_plate, contact_info)  PK(space_id)

Entries:
- #0 Store ParkingSpace. "" @ parking_space => ok
- #1 Store CarOwner. "" @ - => ok
- #2 CarOwner has the field license plate number. "including their license plate number" @ parking_space.license_plate => ok
- #3 CarOwner has the field name. "including their ... name" @ parking_space.owner_name => ok
- #4 CarOwner has the field contact information. "and contact information" @ parking_space.contact_info => ok
- #5 ParkingSpace has the field status. "marks the parking space as occupied ... marks the parking space as empty" @ parking_space.is_occupied => ok
- #6 Each ParkingSpace has one CarOwner. "car owners who have purchased parking spaces" @ parking_space.owner_name, parking_space.license_plate, parking_space.contact_info => ok
- #7 One CarOwner can have many ParkingSpace, and one ParkingSpace many CarOwner. "car owners who have purchased parking spaces" @ - => not stored

## 67552f0a13602ec03b41a95e (metric: pass)

Online gaming platform requirements are as follows:
The platform supports multiple users who can register and log in. User information includes User Name, Password, Gender, Balance, Avatar, and Registration Time.
Each user can participate in multiple matches. Each match records the Match Name, Match Time, and Match Result (Win or Lose).


Schema:
  User(user_name*, password, gender, balance, avatar, registration_time)  PK(user_name)
  Match(user_name*, match_name*, match_time*, match_result)  PK(user_name,match_name,match_time)  user_name->User(user_name)

Entries:
- #0 Store User. "multiple users who can register and log in" @ User => ok
- #1 User has the field User Name. "User information includes User Name" @ User.user_name => ok
- #2 User has the field Password. "User information includes ... Password" @ User.password => ok
- #3 User has the field Gender. "User information includes ... Gender" @ User.gender => ok
- #4 User has the field Balance. "User information includes ... Balance" @ User.balance => ok
- #5 User has the field Avatar. "User information includes ... Avatar" @ User.avatar => ok
- #6 User has the field Registration Time. "User information includes ... Registration Time" @ User.registration_time => ok
- #7 Store Match. "Each user can participate in multiple matches" @ Match => ok
- #8 Match has the field Match Name. "Each match records the Match Name" @ Match.match_name => ok
- #9 Match has the field Match Time. "Each match records the Match Time" @ Match.match_time => ok
- #10 Match has the field Match Result. "Each match records the Match Result (Win or Lose)" @ Match.match_result => ok
- #11 One User can have many Match, and one Match many User. "Each user can participate in multiple matches" @ Match.user_name || Match.match_name, Match.match_time => ok

## 67552f0a13602ec03b41a953 (metric: pass)

This is a government department resource management system, mainly used for managing and tracking resource allocation, reception and donation transactions between government departments. For user management, the system requires users to provide basic information such as username, password and email for registration and login. Each user is assigned a specific role, such as administrator or regular user, with different roles having different operation permissions. The system records all user operations with time and operator for accountability tracking. For organizational structure, the system has multiple supervisory departments, each with a unique name and responsibility description. Under each supervisory department are several work units, which also have unique names and responsibility descriptions, and clearly belong to a specific supervisory department's management. For resource management, the system records basic Attributes such as resource code and name. When a resource transaction occurs, the system records detailed information including the work unit involved, resource code, receiver's user ID, storage location, budget year, and resource acquisition value. To ensure transaction compliance, the system also manages a series of approval documents, recording document names and contents.


Schema:
  users(username, password, email, role, user_id*)  PK(user_id)  user_id->users(user_id)
  supervisory_departments(name*, responsibility_description)  PK(name)
  work_units(name*, responsibility_description, supervisory_department_name)  PK(name)  supervisory_department_name->supervisory_departments(name)
  resources(resource_code*, name)  PK(resource_code)
  transactions(work_unit_name*, resource_code*, receiver_user_id, storage_location, budget_year, acquisition_value, transaction_time*)  PK(work_unit_name,resource_code,transaction_time)  work_unit_name->work_units(name); resource_code->resources(resource_code); receiver_user_id->users(user_id)
  operations_log(operator_user_id*, operation_time*, operation_details)  PK(operator_user_id,operation_time)  operator_user_id->users(user_id)
  approval_documents(document_name*, content)  PK(document_name)

Entries:
- #0 Store User. "users to provide basic information such as username, password and email" @ users => ok
- #1 User has the field username. "users to provide basic information such as username" @ users.username => ok
- #2 User has the field password. "users to provide basic information such as password" @ users.password => ok
- #3 User has the field email. "users to provide basic information such as email" @ users.email => ok
- #4 Store Role. "Each user is assigned a specific role, such as administrator or regular user" @ - => ok
- #5 Each User has one Role. "Each user is assigned a specific role" @ users.role => ok
- #6 Store SupervisoryDepartment. "multiple supervisory departments, each with a unique name and responsibility description" @ supervisory_departments => ok
- #7 SupervisoryDepartment has the field name. "each with a unique name" @ supervisory_departments.name => ok
- #8 SupervisoryDepartment has the field responsibility description. "responsibility description" @ supervisory_departments.responsibility_description => ok
- #9 Store WorkUnit. "several work units, which also have unique names and responsibility descriptions" @ work_units => ok
- #10 WorkUnit has the field name. "work units ... have unique names" @ work_units.name => ok
- #11 WorkUnit has the field responsibility description. "responsibility descriptions" @ work_units.responsibility_description => ok
- #12 Each WorkUnit has one SupervisoryDepartment. "work units ... belong to a specific supervisory department's management" @ work_units.supervisory_department_name => ok
- #13 Store Resource. "records basic Attributes such as resource code and name" @ resources => ok
- #14 Resource has the field code. "resource code" @ resources.resource_code => ok
- #15 Resource has the field name. "resource name" @ resources.name => ok
- #16 Store Transaction. "When a resource transaction occurs, the system records detailed information including the work unit involved, resource code, receiver's user ID, storage location, budget year, and resource acquisition value" @ transactions => ok
- #17 Transaction has the field work unit. "work unit involved" @ transactions.work_unit_name => ok
- #18 Transaction has the field resource code. "resource code" @ transactions.resource_code => ok
- #19 Transaction has the field receiver's user ID. "receiver's user ID" @ transactions.receiver_user_id => ok
- #20 Transaction has the field storage location. "storage location" @ transactions.storage_location => ok
- #21 Transaction has the field budget year. "budget year" @ transactions.budget_year => ok
- #22 Transaction has the field acquisition value. "resource acquisition value" @ transactions.acquisition_value => ok
- #23 Each Transaction has one WorkUnit. "work unit involved" @ transactions.work_unit_name => ok
- #24 Each Transaction has one Resource. "resource code" @ transactions.resource_code => ok
- #25 Each Transaction has one User. "receiver's user ID" @ transactions.receiver_user_id => ok
- #26 Store ApprovalDocument. "system also manages a series of approval documents, recording document names and contents" @ approval_documents => ok
- #27 ApprovalDocument has the field name. "document names" @ approval_documents.document_name => ok
- #28 ApprovalDocument has the field contents. "contents" @ approval_documents.content => ok
- #29 name identify one SupervisoryDepartment (unique). "each with a unique name" @ supervisory_departments.name => ok
- #30 name identify one WorkUnit (unique). "work units ... have unique names" @ work_units.name => ok

## 67552f0a13602ec03b41a814 (metric: fail)

Business requirements for the ecological protection zone management system: An ecological protection zone needs to manage multiple areas, each of which has an area number, name, geographic location, and administrator. The protection zone needs to record the species and number of plants and animals in each area. Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number. The system also needs to record environmental changes within the protection zone, including environmental change record number, temperature, humidity, rainfall, etc., and indicate the time and location of the change.

Schema:
  area(area_number*, name, geographic_location, administrator)  PK(area_number)
  species_record(record_number*, record_time, recorder, species, count, area_number)  PK(record_number)  area_number->area(area_number)
  environmental_change(change_record_number*, temperature, humidity, rainfall, change_time, location)  PK(change_record_number)

Entries:
- #0 Store Area. "multiple areas, each of which has an area number, name, geographic location, and administrator" @ area => ok
- #1 Store PlantRecord. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record => ok
- #2 Store AnimalRecord. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record => ok
- #3 Store EnvironmentalChangeRecord. "record environmental changes within the protection zone, including temperature, humidity, rainfall, etc., and indicate the time and location of the change" @ environmental_change => ok
- #4 Store Administrator. "multiple areas, each of which has an area number, name, geographic location, and administrator" @ area.administrator => ok
- #5 Store Recorder. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.recorder => ok
- #6 Area has the field name. "multiple areas, each of which has an area number, name, geographic location, and administrator" @ area.name => ok
- #7 Area has the field geographic location. "multiple areas, each of which has an area number, name, geographic location, and administrator" @ area.geographic_location => ok
- #8 PlantRecord has the field record time. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.record_time => ok
- #9 PlantRecord has the field plant species. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.species => ok
- #10 PlantRecord has the field number. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.count => ok
- #11 AnimalRecord has the field record time. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.record_time => ok
- #12 AnimalRecord has the field animal species. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.species => ok
- #13 AnimalRecord has the field number. "Each record needs to include the plant and animal record number, record time, recorder, plant and animal species, and number" @ species_record.count => ok
- #14 EnvironmentalChangeRecord has the field temperature. "record environmental changes within the protection zone, including temperature, humidity, rainfall, etc., and indicate the time and location of the change" @ environmental_change.temperature => ok
- #15 EnvironmentalChangeRecord has the field humidity. "record environmental changes within the protection zone, including temperature, humidity, rainfall, etc., and indicate the time and location of the change" @ environmental_change.humidity => ok
- #16 EnvironmentalChangeRecord has the field rainfall. "record environmental changes within the protection zone, including temperature, humidity, rainfall, etc., and indicate the time and location of the change" @ environmental_change.rainfall => ok
- #17 EnvironmentalChangeRecord has the field time. "record environmental changes within the protection zone, including temperature, humidity, rainfall, etc., and indicate the time and location of the change" @ environmental_change.change_time => ok
- #18 EnvironmentalChangeRecord has the field location. "record environmental changes within the protection zone, including temperature, humidity, rainfall, etc., and indicate the time and location of the change" @ environmental_change.location => ok
- #19 Each PlantRecord has one Area. "record the species and number of plants and animals in each area" @ species_record.area_number => ok
- #20 Each AnimalRecord has one Area. "record the species and number of plants and animals in each area" @ species_record.area_number => ok
- #21 Each EnvironmentalChangeRecord has one Area. "record environmental changes within the protection zone ... indicate the time and location of the change" @ - => not stored
- #22 Each Area has one Administrator. "multiple areas, each of which has an area number, name, geographic location, and administrator" @ area.administrator => ok
- #23 Each PlantRecord has one Recorder. "Each record needs to include ... recorder, plant and animal species" @ species_record.recorder => ok
- #24 Each AnimalRecord has one Recorder. "Each record needs to include ... recorder, plant and animal species" @ species_record.recorder => ok

## 67552f0a13602ec03b41a8d1 (metric: pass)

The database is a system for real-time communication or message push. The main functions include:

1. Application management: The system should manage different applications, each with a unique AppID and name.
2. Channel management: Manage channels in applications, support creation, closing, persistence, privatization, online status, and push notifications.
3. Client management: Manage client users of applications, each with a unique ID and user name.
4. Channel subscription: Manage channels subscribed by client users, ensuring that each client can only appear once in each channel.
5. Event logging: Record various events in the channel, including event type, timestamp, and payload content, and support quick query of events by channel ID and timestamp.

Schema:
  Application(app_id*, name)  PK(app_id)
  Channel(channel_id*, app_id, name, is_closed, is_persistent, is_private, is_online, enable_push)  PK(channel_id)  app_id->Application(app_id)
  Client(client_id*, app_id, user_name)  PK(client_id)  app_id->Application(app_id)
  Subscription(client_id*, channel_id*, app_id)  PK(client_id,channel_id)  client_id->Client(client_id); channel_id->Channel(channel_id)
  Event(channel_id*, app_id, event_type*, timestamp*, payload_content)  PK(channel_id,timestamp,event_type)  channel_id->Channel(channel_id)

Entries:
- #0 Store Application. "manage different applications, each with a unique AppID and name" @ Application => ok
- #1 Application has the field name. "each with a unique AppID and name" @ Application.name => ok
- #2 Store Channel. "Manage channels in applications, support creation, closing, persistence, privatization, online status" @ Channel => ok
- #3 Channel has the field persistence. "support ... persistence" @ Channel.is_persistent => ok
- #4 Channel has the field privatization. "support ... privatization" @ Channel.is_private => ok
- #5 Channel has the field online status. "support ... online status" @ Channel.is_online => ok
- #6 Store Client. "Manage client users of applications, each with a unique ID and user name" @ Client => ok
- #7 Client has the field user name. "each with a unique ID and user name" @ Client.user_name => ok
- #8 Store Event. "Record various events in the channel, including event type, timestamp, and payload content" @ Event => ok
- #9 Event has the field event type. "including event type" @ Event.event_type => ok
- #10 Event has the field timestamp. "including ... timestamp" @ Event.timestamp => ok
- #11 Event has the field payload content. "including ... payload content" @ Event.payload_content => ok
- #12 Store Subscription. "Channel subscription: Manage channels subscribed by client users, ensuring that each client can only appear once in each channel" @ Subscription => ok
- #13 Subscription has the field client. "each client can only appear once in each channel" @ Subscription.client_id => ok
- #14 Subscription has the field channel. "each client can only appear once in each channel" @ Subscription.channel_id => ok
- #15 Each Channel has one Application. "Manage channels in applications" @ Channel.app_id => ok
- #16 Each Client has one Application. "client users of applications" @ Client.app_id => ok
- #17 Each Event has one Channel. "events in the channel" @ Event.channel_id => ok
- #18 Each Subscription has one Client. "channels subscribed by client users" @ Subscription.client_id => ok
- #19 Each Subscription has one Channel. "channels subscribed by client users" @ Subscription.channel_id => ok
- #20 name identify one Application (unique). "each with a unique AppID and name" @ - => ok
- #21 client, channel identify one Subscription (unique). "ensuring that each client can only appear once in each channel" @ Subscription.client_id, Subscription.channel_id => ok

## 67552f0a13602ec03b41a7f9 (metric: fail)

A retail merchant requires a system to manage member information, including Member ID, Name, Phone Number, and Points. The merchant operates multiple products and needs to record Product ID and Product Name. Each time a member shops, the system must record the Shopping Time, Store ID, Product ID, Quantity, and Total Price. The system also needs to classify members into levels, with level indicators including cumulative points range and shopping frequency range.

Schema:
  Member(member_id*, name, phone_number, points, level)  PK(member_id)
  Product(product_id*, product_name)  PK(product_id)
  ShoppingRecord(member_id*, shopping_time*, store_id*, product_id*, quantity, total_price)  PK(member_id,shopping_time,store_id,product_id)  member_id->Member(member_id); product_id->Product(product_id)

Entries:
- #0 Store Member. "manage member information, including Member ID, Name, Phone Number, and Points" @ Member => ok
- #1 Member has the field Name. "Name" @ Member.name => ok
- #2 Member has the field Phone Number. "Phone Number" @ Member.phone_number => ok
- #3 Member has the field Points. "Points" @ Member.points => ok
- #4 Store Product. "record Product ID and Product Name" @ Product => ok
- #5 Product has the field Product Name. "Product Name" @ Product.product_name => ok
- #6 Store Shopping. "Each time a member shops, the system must record the Shopping Time, Store ID, Product ID, Quantity, and Total Price" @ ShoppingRecord => ok
- #7 Shopping has the field Shopping Time. "Shopping Time" @ ShoppingRecord.shopping_time => ok
- #8 Shopping has the field Store ID. "Store ID" @ ShoppingRecord.store_id => ok
- #9 Shopping has the field Quantity. "Quantity" @ ShoppingRecord.quantity => ok
- #10 Shopping has the field Total Price. "Total Price" @ ShoppingRecord.total_price => ok
- #11 Store Level. "classify members into levels, with level indicators including cumulative points range and shopping frequency range" @ - => ok
- #12 Level has the field cumulative points range. "cumulative points range" @ - => not stored
- #13 Level has the field shopping frequency range. "shopping frequency range" @ - => not stored
- #14 Each Shopping has one Member. "member shops" @ ShoppingRecord.member_id => ok
- #15 Each Shopping has one Product. "Product ID" @ ShoppingRecord.product_id => ok
- #16 Each Member has one Level. "classify members into levels" @ Member.level => ok

## 67552f0a13602ec03b41a823 (metric: pass)

The gas company needs to manage the billing information of users. Users have a User ID, name, address, and contact information. Each billing record includes a Bill ID, Bill Date, Bill Amount, User ID, and Operator ID. Operators have an Operator ID, name, department, and contact information.

Schema:
  User(user_id*, name, address, contact_info)  PK(user_id)
  Bill(bill_id*, bill_date, bill_amount, user_id, operator_id)  PK(bill_id)  user_id->User(user_id); operator_id->Operator(operator_id)
  Operator(operator_id*, name, department, contact_info)  PK(operator_id)

Entries:
- #0 Store User. "Users have a User ID, name, address, and contact information." @ User => ok
- #1 User has the field name. "Users have a User ID, name, address, and contact information." @ User.name => ok
- #2 User has the field address. "Users have a User ID, name, address, and contact information." @ User.address => ok
- #3 User has the field contact information. "Users have a User ID, name, address, and contact information." @ User.contact_info => ok
- #4 Store Operator. "Operators have an Operator ID, name, department, and contact information." @ Operator => ok
- #5 Operator has the field name. "Operators have an Operator ID, name, department, and contact information." @ Operator.name => ok
- #6 Operator has the field department. "Operators have an Operator ID, name, department, and contact information." @ Operator.department => ok
- #7 Operator has the field contact information. "Operators have an Operator ID, name, department, and contact information." @ Operator.contact_info => ok
- #8 Store Bill. "Each billing record includes a Bill ID, Bill Date, Bill Amount, User ID, and Operator ID." @ Bill => ok
- #9 Bill has the field Bill Date. "Each billing record includes a Bill ID, Bill Date, Bill Amount, User ID, and Operator ID." @ Bill.bill_date => ok
- #10 Bill has the field Bill Amount. "Each billing record includes a Bill ID, Bill Date, Bill Amount, User ID, and Operator ID." @ Bill.bill_amount => ok
- #11 Each Bill has one User. "Each billing record includes ... User ID ..." @ Bill.user_id => ok
- #12 Each Bill has one Operator. "Each billing record includes ... Operator ID ..." @ Bill.operator_id => ok

## 67552f0b13602ec03b41aaa7 (metric: fail)

The system is required to record the basic information of each member, including Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points. The system will manage book information, recording each book's Book ID, Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price. The order management module records each order's Order ID, Username, Sales, Order Date, and Shipping Date. Each order may also contain multiple order details, recording information such as Order Detail ID, Order ID, Book ID, and Quantity. Through the storage and association of this information, the system can effectively manage the related data of members, books, orders, and order details.

Schema:
  Member(member_id*, username, password, name, address, postal_code, telephone, expenditure, points)  PK(member_id)
  Book(book_id*, type_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id); UQ(isbn)
  Order(order_id*, username, sales, order_date, shipping_date)  PK(order_id)
  OrderDetail(order_detail_id*, order_id, book_id, quantity)  PK(order_detail_id)  order_id->Order(order_id); book_id->Book(book_id)

Entries:
- #0 Store Member. "record the basic information of each member" @ Member => ok
- #1 Member has the field Username. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.username => ok
- #2 Member has the field Password. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.password => ok
- #3 Member has the field Name. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.name => ok
- #4 Member has the field Address. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.address => ok
- #5 Member has the field Postal Code. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.postal_code => ok
- #6 Member has the field Telephone. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.telephone => ok
- #7 Member has the field Expenditure. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.expenditure => ok
- #8 Member has the field Points. "Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points" @ Member.points => ok
- #9 Store Book. "manage book information, recording each book's Book ID, Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book => ok
- #10 Book has the field Type Name. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.type_name => ok
- #11 Book has the field Book Title. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.book_title => ok
- #12 Book has the field Author. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.author => ok
- #13 Book has the field Publisher. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.publisher => ok
- #14 Book has the field Publication Date. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.publication_date => ok
- #15 Book has the field ISBN. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.isbn => ok
- #16 Book has the field Price. "Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price" @ Book.price => ok
- #17 Store Order. "order management module records each order's Order ID, Username, Sales, Order Date, and Shipping Date" @ Order => ok
- #18 Order has the field Username. "Order ID, Username, Sales, Order Date, and Shipping Date" @ Order.username => ok
- #19 Order has the field Sales. "Order ID, Username, Sales, Order Date, and Shipping Date" @ Order.sales => ok
- #20 Order has the field Order Date. "Order ID, Username, Sales, Order Date, and Shipping Date" @ Order.order_date => ok
- #21 Order has the field Shipping Date. "Order ID, Username, Sales, Order Date, and Shipping Date" @ Order.shipping_date => ok
- #22 Store OrderDetail. "order may also contain multiple order details, recording Order Detail ID, Order ID, Book ID, and Quantity" @ OrderDetail => ok
- #23 OrderDetail has the field Quantity. "Order Detail ID, Order ID, Book ID, and Quantity" @ OrderDetail.quantity => ok
- #24 Each Order has one Member. "each order is placed by one member" @ Order.username => stored without a foreign key
- #25 Each OrderDetail has one Order. "each order detail belongs to one order" @ OrderDetail.order_id => ok
- #26 Each OrderDetail has one Book. "each order detail references one book" @ OrderDetail.book_id => ok

## 67552f0a13602ec03b41aa04 (metric: pass)

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

Schema:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)

Entries:
- #0 Store User. "manage user basic information" @ users => ok
- #1 Store Property. "manage property information" @ properties => ok
- #2 Store RentalTransaction. "record rental transaction information" @ transactions => ok
- #3 User has the field Username. "Username" @ users.username => ok
- #4 User has the field Password. "Password" @ users.password => ok
- #5 User has the field Email. "Email" @ users.email => ok
- #6 User has the field Phone Number. "Phone Number" @ users.phone_number => ok
- #7 User has the field Role. "Role" @ users.role => ok
- #8 User has the field creation timestamp. "creation and update timestamps of the account" @ users.created_at => ok
- #9 User has the field update timestamp. "creation and update timestamps of the account" @ users.updated_at => ok
- #10 Property has the field Property Title. "Property Title" @ properties.property_title => ok
- #11 Property has the field Description. "Description" @ properties.description => ok
- #12 Property has the field Location. "Location" @ properties.location => ok
- #13 Property has the field Area. "Area" @ properties.area => ok
- #14 Property has the field Rent. "Rent" @ properties.rent => ok
- #15 Property has the field Images. "Images" @ properties.images => ok
- #16 Property has the field Status. "Status" @ properties.status => ok
- #17 Property has the field creation timestamp. "creation and update timestamps of the property" @ properties.created_at => ok
- #18 Property has the field update timestamp. "creation and update timestamps of the property" @ properties.updated_at => ok
- #19 RentalTransaction has the field lease start date. "lease start date" @ transactions.lease_start_date => ok
- #20 RentalTransaction has the field end date. "end date" @ transactions.lease_end_date => ok
- #21 RentalTransaction has the field total rent. "total rent" @ transactions.total_rent => ok
- #22 RentalTransaction has the field transaction status. "transaction status" @ transactions.status => ok
- #23 RentalTransaction has the field creation timestamp. "creation and update timestamps of the transaction" @ transactions.created_at => ok
- #24 RentalTransaction has the field update timestamp. "creation and update timestamps of the transaction" @ transactions.updated_at => ok
- #25 Each Property has one User. "each property record associated with a specific owner" @ properties.owner_id => ok
- #26 Each RentalTransaction has one Property. "the leased property" @ transactions.property_id => ok
- #27 Each RentalTransaction has one User. "tenant" @ transactions.tenant_id => ok

## 67552f0a13602ec03b41a86f (metric: pass)

The land project management system shall meet the following business requirements:

The land management department manages multiple land parcels. Each land parcel has a Land ID, Land Location, and Total Land Area. 

The department manages multiple projects. Each project has a Project ID, Project Name, Project Location, Purpose, and Person in Charge.

Each land usage record shall capture the relationship between the land and project, including Used Land Area, Usage Duration, Current Status, Record Time, and Recording Personnel. 

By recording the usage of land by projects, the system shall ensure reasonable allocation and effective management of land resources. 

A project can use multiple land parcels, and a land parcel can be used by multiple projects successively over time.

Schema:
  land_parcels(land_id*, land_location, total_land_area)  PK(land_id)
  projects(project_id*, project_name, project_location, purpose, person_in_charge)  PK(project_id)
  land_usage_records(land_id*, project_id*, used_land_area, usage_duration, current_status, record_time*, recording_personnel)  PK(land_id,project_id,record_time)  land_id->land_parcels(land_id); project_id->projects(project_id)

Entries:
- #0 Store LandParcel. "The land management department manages multiple land parcels." @ land_parcels => ok
- #1 Store Project. "The department manages multiple projects." @ projects => ok
- #2 Store LandUsage. "Each land usage record shall capture the relationship between the land and project." @ land_usage_records => ok
- #3 LandParcel has the field Land Location. "Each land parcel has a Land ID, Land Location, and Total Land Area." @ land_parcels.land_location => ok
- #4 LandParcel has the field Total Land Area. "Each land parcel has a Land ID, Land Location, and Total Land Area." @ land_parcels.total_land_area => ok
- #5 Project has the field Project Name. "Each project has a Project ID, Project Name, Project Location, Purpose, and Person in Charge." @ projects.project_name => ok
- #6 Project has the field Project Location. "Each project has a Project ID, Project Name, Project Location, Purpose, and Person in Charge." @ projects.project_location => ok
- #7 Project has the field Purpose. "Each project has a Project ID, Project Name, Project Location, Purpose, and Person in Charge." @ projects.purpose => ok
- #8 Project has the field Person in Charge. "Each project has a Project ID, Project Name, Project Location, Purpose, and Person in Charge." @ projects.person_in_charge => ok
- #9 LandUsage has the field Used Land Area. "Each land usage record shall capture the relationship between the land and project, including Used Land Area, Usage Duration, Current Status, Record Time, and Recording Personnel." @ land_usage_records.used_land_area => ok
- #10 LandUsage has the field Usage Duration. "Each land usage record shall capture the relationship between the land and project, including Used Land Area, Usage Duration, Current Status, Record Time, and Recording Personnel." @ land_usage_records.usage_duration => ok
- #11 LandUsage has the field Current Status. "Each land usage record shall capture the relationship between the land and project, including Used Land Area, Usage Duration, Current Status, Record Time, and Recording Personnel." @ land_usage_records.current_status => ok
- #12 LandUsage has the field Record Time. "Each land usage record shall capture the relationship between the land and project, including Used Land Area, Usage Duration, Current Status, Record Time, and Recording Personnel." @ land_usage_records.record_time => ok
- #13 LandUsage has the field Recording Personnel. "Each land usage record shall capture the relationship between the land and project, including Used Land Area, Usage Duration, Current Status, Record Time, and Recording Personnel." @ land_usage_records.recording_personnel => ok
- #14 Each LandUsage has one LandParcel. "Each land usage record shall capture the relationship between the land and project." @ land_usage_records.land_id => ok
- #15 Each LandUsage has one Project. "Each land usage record shall capture the relationship between the land and project." @ land_usage_records.project_id => ok
- #16 One Project can have many LandParcel, and one LandParcel many Project. "A project can use multiple land parcels, and a land parcel can be used by multiple projects successively over time." @ land_usage_records.project_id || land_usage_records.land_id => ok
