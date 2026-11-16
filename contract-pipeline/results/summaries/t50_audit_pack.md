## 1. 67552f0a13602ec03b41aa04

The business requirements for a property rental management system are described as follows: The system shall manage user basic information, including User ID, Username, Password, Email, Phone Number, Role, and the creation and update timestamps of the account. The system shall also manage property information, including Property ID, Property Title, Description, Location, Area, Rent, Images, Status, and the creation and update timestamps of the property, with each property record associated with a specific owner. Additionally, the system shall record rental transaction information, including the leased property, tenant, lease start date, end date, total rent, transaction status, and the creation and update timestamps of the transaction.

GOLD:
  User(Account_Creation_Time, Account_Update_Time, Email, Password, Phone_Number, Role, User_ID*)  PK(User_ID)
  Property(Images, Owner, Property_Area, Property_Creation_Time, Property_Description, Property_ID*, Property_Location, Property_Title, Property_Update_Time, Rent, Status)  PK(Property_ID)  Owner->User(User_ID)
  Rental_Transaction_Record(Lease_End_Date, Lease_Start_Date*, Property_ID*, Total_Rent, Transaction_Creation_Time, Transaction_Status, Transaction_Update_Time, User_ID*)  PK(User_ID,Property_ID,Lease_Start_Date)  Property_ID->Property(Property_ID); User_ID->User(User_ID)
GEN:
  users(user_id*, username, password, email, phone_number, role, created_at, updated_at)  PK(user_id)
  properties(property_id*, property_title, description, location, area, rent, images, status, created_at, updated_at, owner_id)  PK(property_id)  owner_id->users(user_id)
  transactions(property_id*, tenant_id*, lease_start_date*, lease_end_date, total_rent, status, created_at, updated_at)  PK(property_id,tenant_id,lease_start_date)  property_id->properties(property_id); tenant_id->users(user_id)
MATCHED UNDER OTHER NAME: properties.area~Property.Property_Area, properties.description~Property.Property_Description, properties.images~Property.Images, properties.location~Property.Property_Location, properties.owner_id~Property.Owner, properties.property_id~Property.Property_ID, properties.property_title~Property.Property_Title, properties.rent~Property.Rent, properties.status~Property.Status, transactions.lease_end_date~Rental_Transaction_Record.Lease_End_Date, transactions.lease_start_date~Rental_Transaction_Record.Lease_Start_Date, transactions.property_id~Rental_Transaction_Record.Property_ID, transactions.status~Rental_Transaction_Record.Transaction_Status, transactions.tenant_id~Rental_Transaction_Record.User_ID, transactions.total_rent~Rental_Transaction_Record.Total_Rent, users.email~User.Email, users.password~User.Password, users.phone_number~User.Phone_Number, users.role~User.Role, users.user_id~User.User_ID
ERRORS:
  67552f0a13602ec03b41aa04#0 C User.Account_Creation_Time
  67552f0a13602ec03b41aa04#1 C User.Account_Update_Time
  67552f0a13602ec03b41aa04#2 C Property.Property_Creation_Time
  67552f0a13602ec03b41aa04#3 C Property.Property_Update_Time
  67552f0a13602ec03b41aa04#4 C Rental_Transaction_Record.Transaction_Creation_Time
  67552f0a13602ec03b41aa04#5 C Rental_Transaction_Record.Transaction_Update_Time

## 2. 67552f0a13602ec03b41a8eb

A social media platform's user system is designed as follows:
The platform has users. User information includes User ID, First Name, Last Name, Email Address, Avatar Path, Password, and Date of Birth.
Users can post posts. Post information includes Post ID, Poster User ID, Post Title, and Post Content.
Users can also comment on posts. Comment information includes Commenter User ID, Commented Post ID, and Comment Content.

GOLD:
  User(Avatar_Path, Date_of_Birth, Email_Address, First_Name, Last_Name, Password, User_ID*)  PK(User_ID)
  Post(Post_Content, Post_ID*, Post_Title, Poster_User_ID)  PK(Post_ID)  Poster_User_ID->User(User_ID)
  Comment(Comment_Content, Comment_ID*, Commented_Post_ID, Commenter_User_ID)  PK(Comment_ID)  Commented_Post_ID->Post(Post_ID); Commenter_User_ID->User(User_ID)
GEN:
  users(user_id*, first_name, last_name, email_address, avatar_path, password, date_of_birth)  PK(user_id)
  posts(post_id*, poster_user_id, post_title, post_content)  PK(post_id)  poster_user_id->users(user_id)
  comments(commenter_user_id*, commented_post_id*, comment_content)  PK(commenter_user_id,commented_post_id)  commenter_user_id->users(user_id); commented_post_id->posts(post_id)
MATCHED UNDER OTHER NAME: comments.comment_content~Comment.Comment_Content, comments.commented_post_id~Comment.Commented_Post_ID, comments.commenter_user_id~Comment.Commenter_User_ID, posts.post_content~Post.Post_Content, posts.post_id~Post.Post_ID, posts.post_title~Post.Post_Title, posts.poster_user_id~Post.Poster_User_ID, users.avatar_path~User.Avatar_Path, users.date_of_birth~User.Date_of_Birth, users.email_address~User.Email_Address, users.first_name~User.First_Name, users.last_name~User.Last_Name, users.password~User.Password, users.user_id~User.User_ID
ERRORS:
  67552f0a13602ec03b41a8eb#0 C Comment.Comment_ID
  67552f0a13602ec03b41a8eb#1 R rule gold forbids: PK comments(commenter_user_id,commented_post_id)

## 3. 67552f0a13602ec03b41a953

This is a government department resource management system, mainly used for managing and tracking resource allocation, reception and donation transactions between government departments. For user management, the system requires users to provide basic information such as username, password and email for registration and login. Each user is assigned a specific role, such as administrator or regular user, with different roles having different operation permissions. The system records all user operations with time and operator for accountability tracking. For organizational structure, the system has multiple supervisory departments, each with a unique name and responsibility description. Under each supervisory department are several work units, which also have unique names and responsibility descriptions, and clearly belong to a specific supervisory department's management. For resource management, the system records basic Attributes such as resource code and name. When a resource transaction occurs, the system records detailed information including the work unit involved, resource code, receiver's user ID, storage location, budget year, and resource acquisition value. To ensure transaction compliance, the system also manages a series of approval documents, recording document names and contents.


GOLD:
  Role(Operation_permissions, Role_ID*, Role_name)  PK(Role_ID)
  Supervisory_department(Department_ID*, Name, Responsibility_description)  PK(Department_ID)
  Resource(Name, Resource_code*)  PK(Resource_code)
  Approval_document(Document_ID*, Document_content, Document_name)  PK(Document_ID)
  User(Email, Password, Role_ID, User_ID*, Username)  PK(User_ID)  Role_ID->Role(Role_ID)
  Work_unit(Name, Responsibility_description, Supervisory_department_ID, Work_unit_ID*)  PK(Work_unit_ID)  Supervisory_department_ID->Supervisory_department(Department_ID)
  Operation(Operating_user_ID, Operation_ID*, Operation_content, Operation_time)  PK(Operation_ID)  Operating_user_ID->User(User_ID)
  Resource_transaction_record(Budget_year, Receiver_user_ID, Record_ID*, Resource_acquisition_value, Resource_code, Storage_location, Work_unit_ID)  PK(Record_ID)  Receiver_user_ID->User(User_ID); Resource_code->Resource(Resource_code); Work_unit_ID->Work_unit(Work_unit_ID)
GEN:
  users(username, password, email, role, user_id*)  PK(user_id)  user_id->users(user_id)
  supervisory_departments(name*, responsibility_description)  PK(name)
  work_units(name*, responsibility_description, supervisory_department_name)  PK(name)  supervisory_department_name->supervisory_departments(name)
  resources(resource_code*, name)  PK(resource_code)
  transactions(work_unit_name*, resource_code*, receiver_user_id, storage_location, budget_year, acquisition_value, transaction_time*)  PK(work_unit_name,resource_code,transaction_time)  work_unit_name->work_units(name); resource_code->resources(resource_code); receiver_user_id->users(user_id)
  operations_log(operator_user_id*, operation_time*, operation_details)  PK(operator_user_id,operation_time)  operator_user_id->users(user_id)
  approval_documents(document_name*, content)  PK(document_name)
MATCHED UNDER OTHER NAME: approval_documents.content~Approval_document.Document_content, approval_documents.document_name~Approval_document.Document_name, operations_log.operation_details~Operation.Operation_ID, operations_log.operation_time~Operation.Operation_time, operations_log.operator_user_id~Operation.Operating_user_ID, resources.name~Resource.Name, resources.resource_code~Resource.Resource_code, supervisory_departments.name~Supervisory_department.Name, supervisory_departments.responsibility_description~Supervisory_department.Responsibility_description, transactions.acquisition_value~Resource_transaction_record.Resource_acquisition_value, transactions.budget_year~Resource_transaction_record.Budget_year, transactions.receiver_user_id~Resource_transaction_record.Receiver_user_ID, transactions.resource_code~Resource_transaction_record.Resource_code, transactions.storage_location~Resource_transaction_record.Storage_location, transactions.work_unit_name~Resource_transaction_record.Work_unit_ID, users.email~User.Email, users.password~User.Password, users.role~User.Role_ID, users.user_id~User.User_ID, users.username~User.Username, work_units.name~Work_unit.Name, work_units.responsibility_description~Work_unit.Responsibility_description, work_units.supervisory_department_name~Work_unit.Supervisory_department_ID
ERRORS:
  67552f0a13602ec03b41a953#0 T Role(Operation_permissions, Role_ID, Role_name)
  67552f0a13602ec03b41a953#1 C Supervisory_department.Department_ID
  67552f0a13602ec03b41a953#2 C Approval_document.Document_ID
  67552f0a13602ec03b41a953#3 C Work_unit.Work_unit_ID
  67552f0a13602ec03b41a953#4 C Operation.Operation_content
  67552f0a13602ec03b41a953#5 C Resource_transaction_record.Record_ID
  67552f0a13602ec03b41a953#6 R gold rule not enforced: PK operations_log(operation_details)
  67552f0a13602ec03b41a953#7 R rule gold forbids: PK supervisory_departments(name)
  67552f0a13602ec03b41a953#8 R rule gold forbids: PK work_units(name)
  67552f0a13602ec03b41a953#9 R rule gold forbids: PK operations_log(operator_user_id,operation_time)
  67552f0a13602ec03b41a953#10 R rule gold forbids: PK approval_documents(document_name)
  67552f0a13602ec03b41a953#11 R rule gold forbids: FK work_units(supervisory_department_name) -> supervisory_departments(name)
  67552f0a13602ec03b41a953#12 R rule gold forbids: FK transactions(work_unit_name) -> work_units(name)

## 4. 67552f0a13602ec03b41a8c0

This is an email marketing system for managing user accounts, email campaigns, mailing lists, subscriber relationships, and campaign message status. For user management, the system manages user account information, including name, email address, and account status, supporting account creation, deletion, and status updates. For email campaign management, the system supports creating and managing email campaigns, including campaign subject, content, status, and scheduled sending time. Campaigns can be associated with multiple mailing lists, and the system supports campaign planning, sending, cancellation, and failure status management. For mailing list management, the system supports creating and managing mailing lists, including list name and status, with each list being associated with a user account, supporting list creation, deletion, and status updates. For subscriber management, the system manages subscriber information, including name, email address, and subscription status, with each subscriber being associated with a user account, supporting subscriber creation, deletion, unsubscription, and status updates. For subscription relationship management, the system manages relationships between subscribers and mailing lists, supporting subscription relationship creation and deletion. For message status management, the system records creation time and message status for each subscriber in each email campaign, supporting message pending, sent, cancelled, and failed status management.

GOLD:
  User(Account_status, Email_address, Name, User_ID*)  PK(User_ID)
  Email_campaign(Campaign_ID*, Campaign_subject, Content, Scheduled_sending_time, Status)  PK(Campaign_ID)
  Mailing_list(List_name, Mailing_list_ID*, Status, User_ID)  PK(Mailing_list_ID)  User_ID->User(User_ID)
  Subscriber(Email_address, Name, Subscriber_ID*, Subscription_status, User_ID)  PK(Subscriber_ID)  User_ID->User(User_ID)
  Campaign_mailing_list_association(Campaign_ID*, Mailing_list_ID*)  PK(Mailing_list_ID,Campaign_ID)  Campaign_ID->Email_campaign(Campaign_ID); Mailing_list_ID->Mailing_list(Mailing_list_ID)
  Message(Campaign_ID*, Creation_time*, Message_status, Subscriber_ID*)  PK(Subscriber_ID,Campaign_ID,Creation_time)  Campaign_ID->Email_campaign(Campaign_ID); Subscriber_ID->Subscriber(Subscriber_ID)
GEN:
  users(user_id*, name, email_address, account_status)  PK(user_id)
  mailing_lists(list_id*, list_name, list_status, owner_user_id)  PK(list_id)  owner_user_id->users(user_id)
  campaigns(campaign_id*, subject, content, campaign_status, scheduled_time)  PK(campaign_id)
  subscribers(subscriber_id*, name, email_address, subscription_status, owner_user_id)  PK(subscriber_id)  owner_user_id->users(user_id)
  list_subscriptions(subscriber_id*, list_id*)  PK(subscriber_id,list_id)  subscriber_id->subscribers(subscriber_id); list_id->mailing_lists(list_id)
  campaign_messages(campaign_id*, subscriber_id*, creation_time, message_status)  PK(campaign_id,subscriber_id)  campaign_id->campaigns(campaign_id); subscriber_id->subscribers(subscriber_id)
  campaign_list_associations(campaign_id*, list_id*)  PK(campaign_id,list_id)  campaign_id->campaigns(campaign_id); list_id->mailing_lists(list_id)
MATCHED UNDER OTHER NAME: campaign_list_associations.campaign_id~Campaign_mailing_list_association.Campaign_ID, campaign_list_associations.list_id~Campaign_mailing_list_association.Mailing_list_ID, campaign_messages.campaign_id~Message.Campaign_ID, campaign_messages.creation_time~Message.Creation_time, campaign_messages.message_status~Message.Message_status, campaign_messages.subscriber_id~Message.Subscriber_ID, campaigns.campaign_id~Email_campaign.Campaign_ID, campaigns.campaign_status~Email_campaign.Status, campaigns.content~Email_campaign.Content, campaigns.scheduled_time~Email_campaign.Scheduled_sending_time, campaigns.subject~Email_campaign.Campaign_subject, mailing_lists.list_id~Mailing_list.Mailing_list_ID, mailing_lists.list_name~Mailing_list.List_name, mailing_lists.list_status~Mailing_list.Status, mailing_lists.owner_user_id~Mailing_list.User_ID, subscribers.email_address~Subscriber.Email_address, subscribers.name~Subscriber.Name, subscribers.owner_user_id~Subscriber.User_ID, subscribers.subscriber_id~Subscriber.Subscriber_ID, subscribers.subscription_status~Subscriber.Subscription_status, users.account_status~User.Account_status, users.email_address~User.Email_address, users.name~User.Name, users.user_id~User.User_ID
ERRORS:
  67552f0a13602ec03b41a8c0#0 R rule gold forbids: PK campaign_messages(campaign_id,subscriber_id)

## 5. 67552f0a13602ec03b41a9d6

This is a student management system. The system manages student information (student ID, name, gender, age, etc.), class information (class name, major, classroom, etc.), sports team information (team name, activity time, coach, etc.), and dormitory information (dormitory number, building number, administrator, number of residents, etc.). The system also maintains the relationships between students and classes, students and sports teams, and students and dormitories.


GOLD:
  Class(Class_ID*, Class_name, Classroom, Major)  PK(Class_ID)
  Sports_team(Activity_time, Coach, Team_ID*, Team_name)  PK(Team_ID)
  Dormitory(Administrator, Building_number*, Dormitory_number*, Number_of_residents)  PK(Dormitory_number,Building_number)
  Student(Age, Building_number, Class_ID, Dormitory_number, Gender, Name, Student_ID*)  PK(Student_ID)  Building_number->Dormitory(Building_number); Class_ID->Class(Class_ID); Dormitory_number->Dormitory(Dormitory_number)
  Team_membership(Student_ID*, Team_ID*)  PK(Student_ID,Team_ID)  Student_ID->Student(Student_ID); Team_ID->Sports_team(Team_ID)
GEN:
  Student(student_id*, name, gender, age)  PK(student_id)
  Class(class_name*, major, classroom)  PK(class_name)
  SportsTeam(team_name*, activity_time, coach)  PK(team_name)
  Dormitory(dormitory_number*, building_number, administrator, number_of_residents)  PK(dormitory_number)
  StudentClass(student_id*, class_name*)  PK(student_id,class_name)  student_id->Student(student_id); class_name->Class(class_name)
  StudentTeam(student_id*, team_name*)  PK(student_id,team_name)  student_id->Student(student_id); team_name->SportsTeam(team_name)
  StudentDormitory(student_id*, dormitory_number*)  PK(student_id,dormitory_number)  student_id->Student(student_id); dormitory_number->Dormitory(dormitory_number)
MATCHED UNDER OTHER NAME: SportsTeam.activity_time~Sports_team.Activity_time, SportsTeam.coach~Sports_team.Coach, SportsTeam.team_name~Sports_team.Team_name, StudentTeam.student_id~Team_membership.Student_ID, StudentTeam.team_name~Team_membership.Team_ID
ERRORS:
  67552f0a13602ec03b41a9d6#0 C Class.Class_ID
  67552f0a13602ec03b41a9d6#1 C Sports_team.Team_ID
  67552f0a13602ec03b41a9d6#2 C Student.Building_number
  67552f0a13602ec03b41a9d6#3 C Student.Class_ID
  67552f0a13602ec03b41a9d6#4 C Student.Dormitory_number
  67552f0a13602ec03b41a9d6#5 R gold rule not enforced: PK Dormitory(dormitory_number,building_number)
  67552f0a13602ec03b41a9d6#6 R rule gold forbids: PK Class(class_name)
  67552f0a13602ec03b41a9d6#7 R rule gold forbids: PK SportsTeam(team_name)
  67552f0a13602ec03b41a9d6#8 R rule gold forbids: PK Dormitory(dormitory_number)
  67552f0a13602ec03b41a9d6#9 R rule gold forbids: FK StudentTeam(team_name) -> SportsTeam(team_name)

## 6. 67552f0a13602ec03b41a938

The business requirements description for the log management system: The system is designed to record and manage operational logs, supporting the creation, modification, and deletion of logs. The system must capture detailed information for each log, including log level, content, category, and lifecycle (creation, modification, and deletion timestamps). Each log operation must be associated with an operator, who possesses an ID, account, password, contact information, permissions, and user role. By recording the relationship between logs and operators, the system can track the operational history of each log, including operation time, operation type, and execution content. Additionally, the system supports categorized management of logs to ensure the traceability and integrity of log data.

GOLD:
  Log(Log_Category, Log_Content, Log_Creation_Time, Log_Deletion_Time, Log_ID*, Log_Last_Modified_Time, Log_Level)  PK(Log_ID)
  Operator(Account, Contact_Information, ID*, Password)  PK(ID)
  Operation_Log(Execution_Content, Log_ID*, Operation_Time*, Operation_Type, User_ID*)  PK(Log_ID,User_ID,Operation_Time)  Log_ID->Log(Log_ID); User_ID->Operator(ID)
GEN:
  operator(operator_id*, account, password, contact_info, permissions, user_role)  PK(operator_id)
  log(log_id*, log_level, content, category, creation_time, modification_time, deletion_time)  PK(log_id)
  log_operation(log_id*, operator_id*, operation_time*, operation_type, execution_content)  PK(log_id,operator_id,operation_time)  log_id->log(log_id); operator_id->operator(operator_id)
MATCHED UNDER OTHER NAME: log.category~Log.Log_Category, log.content~Log.Log_Content, log.creation_time~Log.Log_Creation_Time, log.deletion_time~Log.Log_Deletion_Time, log_operation.execution_content~Operation_Log.Execution_Content, log_operation.log_id~Operation_Log.Log_ID, log_operation.operation_time~Operation_Log.Operation_Time, log_operation.operation_type~Operation_Log.Operation_Type, log_operation.operator_id~Operation_Log.User_ID, operator.contact_info~Operator.Contact_Information, operator.operator_id~Operator.ID
ERRORS:
  67552f0a13602ec03b41a938#0 C Log.Log_Last_Modified_Time

## 7. 67552f0a13602ec03b41a7f7

Business requirements for wholesaler customer management system: A wholesaler needs to manage its customer information, including customer number, name, address, contact person, and phone number. Every time a customer places an order, the order number, customer number, order time, product number, quantity, and total price need to be recorded. The system also needs to rate the customer's credit, and the rating indicators include the number of historical orders and the order amount (which can be exported based on order records).

GOLD:
  Customer(Address, Contact_Person, Customer_ID*, Name, Phone_Number)  PK(Customer_ID)
  Order(Customer_ID, Order_ID*, Order_Time, Total_Price)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Customer_Credit_Rating(Credit_Rating, Customer_ID*)  PK(Customer_ID)  Customer_ID->Customer(Customer_ID)
  Order_Detail(Order_Detail_ID*, Order_ID, Product_ID, Quantity)  PK(Order_Detail_ID)  Order_ID->Order(Order_ID)
GEN:
  Customer(customer_number*, name, address, contact_person, phone_number, credit_rating)  PK(customer_number)
  Order(order_number*, customer_number, order_time, product_number, quantity, total_price)  PK(order_number)  customer_number->Customer(customer_number)
MATCHED UNDER OTHER NAME: Customer.customer_number~Customer.Customer_ID, Order.customer_number~Order.Customer_ID, Order.order_number~Order.Order_ID
ERRORS:
  67552f0a13602ec03b41a7f7#0 T Customer_Credit_Rating(Credit_Rating, Customer_ID)
  67552f0a13602ec03b41a7f7#1 T Order_Detail(Order_Detail_ID, Order_ID, Product_ID, Quantity)

## 8. 67552f0b13602ec03b41aa3d

This is a space exploration mission management system. For probe management, the system records basic probe information including probe ID, name, weight, launch date, and service life, maintains the scientific instrument configuration carried by the probe, and tracks the probe's operational status and remaining fuel.

For celestial target management, the system records basic information about observed celestial bodies, including celestial body ID, name, type (planet/asteroid/comet etc.), maintains orbital parameters and physical characteristics, while recording existing observational data (observation time, observation data, observation results, observation accuracy, etc.) and research value.

For scientific instrument management, the system records basic instrument information including instrument ID, name, weight, power consumption, accuracy, etc., and maintains instrument operating parameters and calibration data.

For exploration mission management, the system records the probe's flight trajectory and target celestial bodies, records mission execution status and scientific data acquisition status, while maintaining mission priority and resource allocation.


GOLD:
  Probe(Launch_date, Name, Operational_status, Probe_ID*, Remaining_fuel, Service_life, Weight)  PK(Probe_ID)
  Scientific_instrument(Accuracy, Calibration_data, Instrument_ID*, Name, Operating_parameters, Power_consumption, Weight)  PK(Instrument_ID)
  Celestial_body(Celestial_ID*, Name, Orbital_parameters, Physical_characteristics, Research_value, Type)  PK(Celestial_ID)
  Probe_instrument_configuration(Instrument_ID*, Probe_ID*)  PK(Probe_ID,Instrument_ID)  Instrument_ID->Scientific_instrument(Instrument_ID); Probe_ID->Probe(Probe_ID)
  Observation_record(Celestial_ID, Observation_accuracy, Observation_data, Observation_results, Observation_time, Record_ID*)  PK(Record_ID)  Celestial_ID->Celestial_body(Celestial_ID)
  Exploration_mission(Celestial_ID*, Execution_status, Mission_priority, Mission_resource_allocation, Probe_ID*, Probe_flight_trajectory, Scientific_data_acquisition_status)  PK(Probe_ID,Celestial_ID)  Celestial_ID->Celestial_body(Celestial_ID); Probe_ID->Probe(Probe_ID)
GEN:
  probe(probe_id*, name, weight, launch_date, service_life, operational_status, remaining_fuel)  PK(probe_id)
  instrument(instrument_id*, name, weight, power_consumption, accuracy, operating_parameters, calibration_data)  PK(instrument_id)
  probe_instrument(probe_id*, instrument_id*)  PK(probe_id,instrument_id)  probe_id->probe(probe_id); instrument_id->instrument(instrument_id)
  celestial_body(body_id*, name, type, orbital_parameters, physical_characteristics, research_value)  PK(body_id)
  observation(body_id*, observation_time*, observation_data, observation_results, observation_accuracy)  PK(body_id,observation_time)  body_id->celestial_body(body_id)
  mission(mission_id*, probe_id, target_body_id, flight_trajectory, execution_status, data_acquisition_status, priority, resource_allocation)  PK(mission_id)  probe_id->probe(probe_id); target_body_id->celestial_body(body_id)
MATCHED UNDER OTHER NAME: instrument.accuracy~Scientific_instrument.Accuracy, instrument.calibration_data~Scientific_instrument.Calibration_data, instrument.instrument_id~Scientific_instrument.Instrument_ID, instrument.name~Scientific_instrument.Name, instrument.operating_parameters~Scientific_instrument.Operating_parameters, instrument.power_consumption~Scientific_instrument.Power_consumption, instrument.weight~Scientific_instrument.Weight, mission.data_acquisition_status~Exploration_mission.Scientific_data_acquisition_status, mission.execution_status~Exploration_mission.Execution_status, mission.flight_trajectory~Exploration_mission.Probe_flight_trajectory, mission.priority~Exploration_mission.Mission_priority, mission.probe_id~Exploration_mission.Probe_ID, mission.resource_allocation~Exploration_mission.Mission_resource_allocation, observation.body_id~Observation_record.Record_ID, observation.observation_accuracy~Observation_record.Observation_accuracy, observation.observation_data~Observation_record.Observation_data, observation.observation_results~Observation_record.Observation_results, observation.observation_time~Observation_record.Observation_time, probe_instrument.instrument_id~Probe_instrument_configuration.Instrument_ID, probe_instrument.probe_id~Probe_instrument_configuration.Probe_ID
ERRORS:
  67552f0b13602ec03b41aa3d#0 C Celestial_body.Celestial_ID
  67552f0b13602ec03b41aa3d#1 C Observation_record.Celestial_ID
  67552f0b13602ec03b41aa3d#2 C Exploration_mission.Celestial_ID
  67552f0b13602ec03b41aa3d#3 R gold rule not enforced: PK observation(body_id)
  67552f0b13602ec03b41aa3d#4 R rule gold forbids: PK observation(body_id,observation_time)

## 9. 67552f0a13602ec03b41a91d

The design of a technology conference management system is as follows:
The conference has participants, whose information includes Participant ID, Name, Company, and Email.
The conference offers various types of tickets, with ticket information including Ticket ID, Name, Description, Price, and whether it includes workshops, with each participant limited to purchasing one ticket.
Participants can use discount codes to purchase tickets, with discount code information including Code, Name, Type, and Amount.
After purchasing tickets, participant ticket records are generated, containing Participant ID, Ticket ID, Discount Code ID, and Net Price.
The conference schedules multiple meetings, with meeting information including Name, Description, Date, Start Time, End Time, and Room.
Furthermore, the conference also offers workshops, with workshop information including Name, Description, Requirements, Location, Date, Start Time, End Time, and Capacity.
Each meeting or workshop can have multiple speakers, with speaker information including Name, Company, and Description.

GOLD:
  Ticket_Type(Description, Includes_Workshop, Name, Price, Ticket_ID*)  PK(Ticket_ID)
  Discount_Code(Amount, Discount_Code_ID*, Name, Type)  PK(Discount_Code_ID)
  Meeting(Date, Description, End_Time, Meeting_ID*, Name, Room, Start_Time)  PK(Meeting_ID)
  Workshop(Capacity, Date, Description, End_Time, Location, Name, Requirements, Start_Time, Workshop_ID*)  PK(Workshop_ID)
  Speaker(Bio, Company, Name, Speaker_ID*)  PK(Speaker_ID)
  Participant(Company, Discount_Code_ID, Email, Name, Participant_ID*, Ticket_ID)  PK(Participant_ID)  Discount_Code_ID->Discount_Code(Discount_Code_ID); Ticket_ID->Ticket_Type(Ticket_ID)
  Meeting_Speaker(Meeting_ID*, Speaker_ID*)  PK(Meeting_ID,Speaker_ID)  Meeting_ID->Meeting(Meeting_ID); Speaker_ID->Speaker(Speaker_ID)
  Workshop_Speaker(Speaker_ID*, Workshop_ID*)  PK(Workshop_ID,Speaker_ID)  Speaker_ID->Speaker(Speaker_ID); Workshop_ID->Workshop(Workshop_ID)
GEN:
  Participant(participant_id*, name, company, email)  PK(participant_id)
  Ticket(ticket_id*, name, description, price, includes_workshops)  PK(ticket_id)
  DiscountCode(code*, name, type, amount)  PK(code)
  ParticipantTicket(participant_id*, ticket_id, discount_code, net_price)  PK(participant_id)  participant_id->Participant(participant_id); ticket_id->Ticket(ticket_id); discount_code->DiscountCode(code)
  Meeting(name*, description, date*, start_time*, end_time, room)  PK(name,date,start_time)
  Workshop(name*, description, requirements, location, date*, start_time*, end_time, capacity)  PK(name,date,start_time)
  Speaker(name*, company*, description)  PK(name,company)
  MeetingSpeaker(meeting_name*, speaker_name*)  PK(meeting_name,speaker_name)
  WorkshopSpeaker(workshop_name*, speaker_name*)  PK(workshop_name,speaker_name)
MATCHED UNDER OTHER NAME: DiscountCode.amount~Discount_Code.Amount, DiscountCode.code~Discount_Code.Discount_Code_ID, DiscountCode.name~Discount_Code.Name, DiscountCode.type~Discount_Code.Type, MeetingSpeaker.meeting_name~Meeting_Speaker.Meeting_ID, MeetingSpeaker.speaker_name~Meeting_Speaker.Speaker_ID, Ticket.description~Ticket_Type.Description, Ticket.includes_workshops~Ticket_Type.Includes_Workshop, Ticket.name~Ticket_Type.Name, Ticket.price~Ticket_Type.Price, Ticket.ticket_id~Ticket_Type.Ticket_ID, WorkshopSpeaker.speaker_name~Workshop_Speaker.Speaker_ID, WorkshopSpeaker.workshop_name~Workshop_Speaker.Workshop_ID
ERRORS:
  67552f0a13602ec03b41a91d#0 C Meeting.Meeting_ID
  67552f0a13602ec03b41a91d#1 C Workshop.Workshop_ID
  67552f0a13602ec03b41a91d#2 C Speaker.Bio
  67552f0a13602ec03b41a91d#3 C Speaker.Speaker_ID
  67552f0a13602ec03b41a91d#4 C Participant.Discount_Code_ID
  67552f0a13602ec03b41a91d#5 C Participant.Ticket_ID
  67552f0a13602ec03b41a91d#6 R rule gold forbids: PK Meeting(name,date,start_time)
  67552f0a13602ec03b41a91d#7 R rule gold forbids: PK Workshop(name,date,start_time)
  67552f0a13602ec03b41a91d#8 R rule gold forbids: PK Speaker(name,company)

## 10. 67552f0a13602ec03b41a8aa

In modern enterprises, the management and evaluation of technology solutions is an important part of ensuring that technology investment generates maximum value and promotes business innovation. With the rapid development of information technology, various technology solutions (such as software tools, hardware equipment, cloud services, artificial intelligence systems, etc.) have become key means for enterprises to improve efficiency, reduce costs, and optimize products and services. However, how to effectively manage and evaluate these technology solutions to ensure that they meet business needs and achieve expected results has become a challenge for enterprises.
Therefore, enterprises need a dedicated technology solution management and evaluation system. Management of technology solutions: record and track the selection, implementation and maintenance process of various technology solutions to ensure that they can continue to meet the technology needs of the enterprise.
Evaluation of solutions: evaluate the effectiveness of various technology solutions, evaluate their cost-effectiveness, implementation progress, user feedback, etc.

GOLD:
  User(Email, Gender, Name, Phone, User_ID*)  PK(User_ID)
  Technical_solution(Implementation_expected_end_date, Implementation_start_date, Solution_description, Solution_name, Status, Technical_solution_ID*)  PK(Technical_solution_ID)
  Employee(Contact_number, Email, Employee_ID*, Gender, Name)  PK(Employee_ID)
  Technical_solution_feedback(Feedback_content, Feedback_date*, Satisfaction, Technical_solution_ID*, User_ID*, User_suggestion)  PK(User_ID,Technical_solution_ID,Feedback_date)  Technical_solution_ID->Technical_solution(Technical_solution_ID); User_ID->User(User_ID)
  Technical_solution_evaluation(Employee_ID*, Evaluation_content, Evaluation_date*, Evaluation_indicators, Evaluation_results, Technical_solution_ID*)  PK(Technical_solution_ID,Employee_ID,Evaluation_date)  Employee_ID->Employee(Employee_ID); Technical_solution_ID->Technical_solution(Technical_solution_ID)
GEN:
  technology_solution(solution_id*, solution_name, solution_type, selection_date, implementation_start_date, implementation_end_date, maintenance_start_date, maintenance_end_date, cost, business_need_description)  PK(solution_id)
  evaluation_record(solution_id*, evaluation_date*, effectiveness_score, cost_effectiveness_score, implementation_progress_percent, user_feedback)  PK(solution_id,evaluation_date)  solution_id->technology_solution(solution_id)
MATCHED UNDER OTHER NAME: evaluation_record.effectiveness_score~Technical_solution_evaluation.Evaluation_results, evaluation_record.evaluation_date~Technical_solution_evaluation.Evaluation_date, evaluation_record.solution_id~Technical_solution_evaluation.Technical_solution_ID, technology_solution.implementation_end_date~Technical_solution.Implementation_expected_end_date, technology_solution.implementation_start_date~Technical_solution.Implementation_start_date, technology_solution.solution_id~Technical_solution.Technical_solution_ID, technology_solution.solution_name~Technical_solution.Solution_name, technology_solution.solution_type~Technical_solution.Solution_description
ERRORS:
  67552f0a13602ec03b41a8aa#0 T User(Email, Gender, Name, Phone, User_ID)
  67552f0a13602ec03b41a8aa#1 T Employee(Contact_number, Email, Employee_ID, Gender, Name)
  67552f0a13602ec03b41a8aa#2 T Technical_solution_feedback(Feedback_content, Feedback_date, Satisfaction, Technical_solution_ID, User_ID, User_suggestion)
  67552f0a13602ec03b41a8aa#3 C Technical_solution.Status
  67552f0a13602ec03b41a8aa#4 C Technical_solution_evaluation.Employee_ID
  67552f0a13602ec03b41a8aa#5 C Technical_solution_evaluation.Evaluation_content
  67552f0a13602ec03b41a8aa#6 C Technical_solution_evaluation.Evaluation_indicators
  67552f0a13602ec03b41a8aa#7 R rule gold forbids: PK evaluation_record(solution_id,evaluation_date)

## 11. 67552f0b13602ec03b41aab6

This is an online bookstore backend database system. For member management, the system records basic information for each member, including unique member ID, username, password, name, address, postal code, phone number, consumption amount and points. For book management, the system records basic information for each book, including unique book ID, category name, book title, author, publisher, publication date, ISBN and price. For order management, the system records basic information for each order, including unique order ID, member username, sales amount, order date and shipping date, where the order date cannot be later than the shipping date. Each order can contain multiple books, and the system needs to record the purchase quantity for each book.

GOLD:
  Member(Address, Consumption_amount, Member_ID*, Name, Password, Phone, Points, Postal_code, Username)  PK(Member_ID)
  Book(Author, Book_title, Category_name, ISBN*, Price, Publication_date, Publisher)  PK(ISBN)
  Order(Member_ID, Order_ID*, Order_date, Sales_amount, Shipping_date)  PK(Order_ID)  Member_ID->Member(Member_ID)
  Purchase(ISBN*, Order_ID*, Quantity)  PK(Order_ID,ISBN)  ISBN->Book(ISBN); Order_ID->Order(Order_ID)
GEN:
  Member(member_id*, username, password, name, address, postal_code, phone_number, consumption_amount, points)  PK(member_id)
  Book(book_id*, category_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id)
  Order(order_id*, member_username, sales_amount, order_date, shipping_date)  PK(order_id)
  OrderItem(order_id*, book_id*, purchase_quantity)  PK(order_id,book_id)  order_id->Order(order_id); book_id->Book(book_id)
MATCHED UNDER OTHER NAME: Member.phone_number~Member.Phone, Order.member_username~Order.Member_ID, OrderItem.order_id~Purchase.Order_ID, OrderItem.purchase_quantity~Purchase.Quantity
ERRORS:
  67552f0b13602ec03b41aab6#0 C Purchase.ISBN
  67552f0b13602ec03b41aab6#1 R gold rule not enforced: PK Book(isbn)
  67552f0b13602ec03b41aab6#2 R gold rule not enforced: FK Order(member_username) -> Member(member_id)

## 12. 67552f0a13602ec03b41a83e

 The primary function of the mine and processing plant production management system is to manage the production situation of the mine, track the extraction and processing of the ore, and ensure the efficiency and traceability of the entire mineral resource extraction and processing flow. The system supports the entry of basic information for mines and processing plants, employee information management, and records data such as the extraction and processing quantities and costs of the ore. The following is a specific business description:
  
  Mine Management:
  The system can manage information for multiple mines, including mine name, location, and the person in charge. Each mine is managed by a person in charge, ensuring that the management and production activities of the mine are effectively supervised and executed.
  
  Ore Management:
  The system can record information for different types of ores, including the ore name and characteristics. As an important resource in mine production, the management of ore information is crucial for production scheduling and subsequent processing.
  
  Processing Plant Management:
  The system can manage basic information for processing plants, including the processing plant name, location, and the person in charge. Each processing plant is managed by a person in charge, ensuring that the processing activities are carried out smoothly and meet quality standards.
  
  Ore Output Management:
  The system can record the types and quantities of ore produced by each mine at specific times. By associating with ore information, it can track the source of the ore and its extraction amount, providing data support for subsequent processing stages.
  
  Ore Processing Management:
  The system can record the processing conditions of each processing plant for the ore, including processing date, processing quantity, and processing cost. Through such records, the processing progress and cost of each batch of ore can be tracked, providing basic data for cost control and output analysis.
  
  Employee Management:
  The system can record all employee information, including name, phone number, gender, age, and contact information. The management of employee information is crucial for the production scheduling and responsibility allocation of the mines and processing plants, ensuring that each task is responsibly handled.
  
  Through this system, the production of mines, the extraction and processing of ore, and the management of employees can all be comprehensively monitored and managed. The system provides data support for various stages of mine production, helping decision-makers optimize resource allocation, enhance production efficiency, and ensure the transparency and traceability of the entire production process.
  

GOLD:
  Ore(Characteristics, Name, Ore_ID*)  PK(Ore_ID)
  Working_Employees(Age, Email, Employee_ID*, Gender, Name, Phone)  PK(Employee_ID)
  Mine(Location, Mine_ID*, Name, Person_In_Charge_ID)  PK(Mine_ID)  Person_In_Charge_ID->Working_Employees(Employee_ID)
  Processing_Plant(Location, Name, Person_In_Charge_ID, Processing_Plant_ID*)  PK(Processing_Plant_ID)  Person_In_Charge_ID->Working_Employees(Employee_ID)
  Output_Ore(Mine_ID*, Ore_ID*, Output_Quantity, Output_Time*)  PK(Mine_ID,Ore_ID,Output_Time)  Mine_ID->Mine(Mine_ID); Ore_ID->Ore(Ore_ID)
  Processing_Plant_Processing_Ore(Ore_ID*, Processing_Cost, Processing_Date*, Processing_Plant_ID*, Processing_Quantity)  PK(Ore_ID,Processing_Plant_ID,Processing_Date)  Ore_ID->Ore(Ore_ID); Processing_Plant_ID->Processing_Plant(Processing_Plant_ID)
GEN:
  mine(mine_id*, mine_name, location, person_in_charge_id)  PK(mine_id)  person_in_charge_id->employee(employee_id)
  ore_type(ore_id*, ore_name, characteristics)  PK(ore_id)
  processing_plant(plant_id*, plant_name, location, person_in_charge_id)  PK(plant_id)  person_in_charge_id->employee(employee_id)
  employee(employee_id*, name, phone_number, gender, age, contact_info)  PK(employee_id)
  ore_output(mine_id*, ore_id*, production_date*, quantity)  PK(mine_id,ore_id,production_date)  mine_id->mine(mine_id); ore_id->ore_type(ore_id)
  ore_processing(plant_id*, ore_id*, processing_date*, quantity, cost)  PK(plant_id,ore_id,processing_date)  plant_id->processing_plant(plant_id); ore_id->ore_type(ore_id)
MATCHED UNDER OTHER NAME: employee.age~Working_Employees.Age, employee.employee_id~Working_Employees.Employee_ID, employee.gender~Working_Employees.Gender, employee.name~Working_Employees.Name, employee.phone_number~Working_Employees.Phone, mine.mine_name~Mine.Name, ore_output.mine_id~Output_Ore.Mine_ID, ore_output.ore_id~Output_Ore.Ore_ID, ore_output.quantity~Output_Ore.Output_Quantity, ore_processing.cost~Processing_Plant_Processing_Ore.Processing_Cost, ore_processing.ore_id~Processing_Plant_Processing_Ore.Ore_ID, ore_processing.plant_id~Processing_Plant_Processing_Ore.Processing_Plant_ID, ore_processing.processing_date~Processing_Plant_Processing_Ore.Processing_Date, ore_processing.quantity~Processing_Plant_Processing_Ore.Processing_Quantity, ore_type.characteristics~Ore.Characteristics, ore_type.ore_id~Ore.Ore_ID, ore_type.ore_name~Ore.Name, processing_plant.plant_id~Processing_Plant.Processing_Plant_ID, processing_plant.plant_name~Processing_Plant.Name
ERRORS:
  67552f0a13602ec03b41a83e#0 C Working_Employees.Email
  67552f0a13602ec03b41a83e#1 C Output_Ore.Output_Time

## 13. 67552f0a13602ec03b41a93d

The main function of a commercial sales management system is to manage customer orders, supplier information, product information, and salesperson performance. The tables involved in the system include customers, suppliers, products, staff, and related order and sales records. The core requirements of the system are: Manage customer information: record basic customer information, including contact information, address, etc. Manage supplier information: track the supplier source of the product, and record the supplier's contact information and address. Manage product information: store detailed information about the product, including product name, description, and inventory quantity. Manage staff information: record information about staff related to operations (such as salespersons, buyers, etc.). Order and sales records: track product information purchased from suppliers and sold to customers.

GOLD:
  Customer(Address, Contact, Gender, ID*, Name)  PK(ID)
  Supplier(Address, Contact, ID*, Name)  PK(ID)
  Product(Description, ID*, Inventory_Quantity, Name)  PK(ID)
  Staff(ID*, Name, Phone, Position)  PK(ID)
  Purchase_from_Supplier(Operator_ID, Product_ID*, Purchase_Product_Unit_Price, Purchase_Quantity, Purchase_Time*, Supplier_ID*)  PK(Supplier_ID,Product_ID,Purchase_Time)  Operator_ID->Staff(ID); Product_ID->Product(ID); Supplier_ID->Supplier(ID)
  Sales_Product(Customer_ID*, Operator_ID, Product_ID*, Quantity_of_Sales_Product, Sales_Time*, Unit_Price_of_Sales_Product)  PK(Product_ID,Customer_ID,Sales_Time)  Customer_ID->Customer(ID); Operator_ID->Staff(ID); Product_ID->Product(ID)
GEN:
  customers(customer_id*, name, contact_info, address)  PK(customer_id)
  suppliers(supplier_id*, name, contact_info, address)  PK(supplier_id)
  products(product_id*, name, description, inventory_quantity, supplier_id)  PK(product_id)  supplier_id->suppliers(supplier_id)
  staff(staff_id*, name, role)  PK(staff_id)
  orders(order_id*, customer_id, staff_id, order_date)  PK(order_id)  customer_id->customers(customer_id); staff_id->staff(staff_id)
  order_items(order_id*, product_id*, quantity, unit_price)  PK(order_id,product_id)  order_id->orders(order_id); product_id->products(product_id)
  purchase_records(record_id*, supplier_id, product_id, purchase_date, quantity, unit_cost)  PK(record_id)  supplier_id->suppliers(supplier_id); product_id->products(product_id)
MATCHED UNDER OTHER NAME: customers.address~Customer.Address, customers.contact_info~Customer.Contact, customers.customer_id~Customer.ID, customers.name~Customer.Name, order_items.order_id~Sales_Product.Customer_ID, order_items.product_id~Sales_Product.Product_ID, order_items.quantity~Sales_Product.Quantity_of_Sales_Product, order_items.unit_price~Sales_Product.Unit_Price_of_Sales_Product, products.description~Product.Description, products.inventory_quantity~Product.Inventory_Quantity, products.name~Product.Name, products.product_id~Product.ID, purchase_records.product_id~Purchase_from_Supplier.Product_ID, purchase_records.purchase_date~Purchase_from_Supplier.Purchase_Time, purchase_records.quantity~Purchase_from_Supplier.Purchase_Quantity, purchase_records.record_id~Purchase_from_Supplier.Operator_ID, purchase_records.supplier_id~Purchase_from_Supplier.Supplier_ID, purchase_records.unit_cost~Purchase_from_Supplier.Purchase_Product_Unit_Price, staff.staff_id~Staff.ID, suppliers.address~Supplier.Address, suppliers.contact_info~Supplier.Contact, suppliers.name~Supplier.Name, suppliers.supplier_id~Supplier.ID
ERRORS:
  67552f0a13602ec03b41a93d#0 C Customer.Gender
  67552f0a13602ec03b41a93d#1 C Staff.Phone
  67552f0a13602ec03b41a93d#2 C Staff.Position
  67552f0a13602ec03b41a93d#3 C Sales_Product.Operator_ID
  67552f0a13602ec03b41a93d#4 C Sales_Product.Sales_Time
  67552f0a13602ec03b41a93d#5 R gold rule not enforced: PK purchase_records(supplier_id,product_id,purchase_date)
  67552f0a13602ec03b41a93d#6 R gold rule not enforced: FK purchase_records(record_id) -> staff(staff_id)
  67552f0a13602ec03b41a93d#7 R gold rule not enforced: FK order_items(order_id) -> customers(customer_id)
  67552f0a13602ec03b41a93d#8 R rule gold forbids: PK order_items(order_id,product_id)
  67552f0a13602ec03b41a93d#9 R rule gold forbids: PK purchase_records(record_id)

## 14. 67552f0a13602ec03b41a80b

This is a Publishing House Book Management System. For book management, the system needs to manage multiple books, with each book containing information such as ISBN number, book title, publication date, and category. For author management, the system records multiple authors' information for each book, including author ID, name, email, and address. For editor management, the system maintains multiple editors' information for each book, including editor ID, name, email, and office location. For book relationship management, the system needs to record authors and editors for each book, including book ISBN number, author ID, and editor ID.


GOLD:
  Book(Book_title, Category, ISBN*, Publication_date)  PK(ISBN)
  Author(Address, Author_ID*, Email, Name)  PK(Author_ID)
  Editor(Editor_ID*, Email, Name, Office_location)  PK(Editor_ID)
  Book_author(Author_ID*, ISBN*)  PK(ISBN,Author_ID)  Author_ID->Author(Author_ID); ISBN->Book(ISBN)
  Book_editor(Editor_ID*, ISBN*)  PK(ISBN,Editor_ID)  Editor_ID->Editor(Editor_ID); ISBN->Book(ISBN)
GEN:
  Book(isbn*, title, publication_date, category)  PK(isbn)
  Author(author_id*, name, email, address)  PK(author_id)
  Editor(editor_id*, name, email, office_location)  PK(editor_id)
  Book_Author_Editor(isbn*, author_id*, editor_id*)  PK(isbn,author_id,editor_id)  isbn->Book(isbn); author_id->Author(author_id); editor_id->Editor(editor_id)
MATCHED UNDER OTHER NAME: Book.title~Book.Book_title, Book_Author_Editor.author_id~Book_author.Author_ID, Book_Author_Editor.isbn~Book_author.ISBN
ERRORS:
  67552f0a13602ec03b41a80b#0 T Book_editor(Editor_ID, ISBN)
  67552f0a13602ec03b41a80b#1 R gold rule not enforced: PK Book_Author_Editor(isbn,author_id)

## 15. 67552f0b13602ec03b41aab0

This is a Patient Monitoring System. For patient management, the system records each patient's basic information, including unique medical record number, name, gender, address, ID card number, phone number, and admission time. For vital signs management, the system periodically collects patients' vital sign data, such as body temperature, blood pressure, heart rate, etc. Each vital sign has its upper and lower limits for normal range, which doctors can add or update. The system formats the collected vital sign data and stores it in logs, while comparing these data with preset normal ranges, sending warning messages if limits are exceeded. The system generates medical records based on vital sign data, recording diagnosis time and content. For treatment management, the system generates treatment recommendations based on vital sign data and medical records, which doctors and nurses can query to provide treatment accordingly.

GOLD:
  Patient(Address, Admission_time, Gender, ID_card_number, Medical_record_number*, Name, Phone_number)  PK(Medical_record_number)
  Vital_signs(Feature_name*, Normal_range_lower_limit, Normal_range_upper_limit)  PK(Feature_name)
  Monitoring(Feature_name*, Feature_value, Medical_record_number*, Record_time*)  PK(Medical_record_number,Feature_name,Record_time)  Feature_name->Vital_signs(Feature_name); Medical_record_number->Patient(Medical_record_number)
GEN:
  Patient(medical_record_number*, name, gender, address, id_card_number, phone_number, admission_time)  PK(medical_record_number)
  VitalSignDefinition(sign_name*, upper_limit, lower_limit)  PK(sign_name)
  VitalSignLog(medical_record_number*, sign_name*, record_time*, value)  PK(medical_record_number,sign_name,record_time)  medical_record_number->Patient(medical_record_number); sign_name->VitalSignDefinition(sign_name)
  WarningMessage(medical_record_number*, sign_name*, message_time*, message_content)  PK(medical_record_number,sign_name,message_time)  medical_record_number->Patient(medical_record_number); sign_name->VitalSignDefinition(sign_name)
  MedicalRecord(medical_record_number*, diagnosis_time*, diagnosis_content)  PK(medical_record_number,diagnosis_time)  medical_record_number->Patient(medical_record_number)
  TreatmentRecommendation(medical_record_number*, recommendation_time*, recommendation_content)  PK(medical_record_number,recommendation_time)  medical_record_number->Patient(medical_record_number)
MATCHED UNDER OTHER NAME: VitalSignDefinition.lower_limit~Vital_signs.Normal_range_lower_limit, VitalSignDefinition.upper_limit~Vital_signs.Normal_range_upper_limit, VitalSignLog.medical_record_number~Monitoring.Medical_record_number, VitalSignLog.record_time~Monitoring.Record_time, VitalSignLog.value~Monitoring.Feature_value
ERRORS:
  67552f0b13602ec03b41aab0#0 C Vital_signs.Feature_name
  67552f0b13602ec03b41aab0#1 C Monitoring.Feature_name

## 16. 67552f0b13602ec03b41aaa7

The system is required to record the basic information of each member, including Member ID, Username, Password, Name, Address, Postal Code, Telephone, Expenditure, and Points. The system will manage book information, recording each book's Book ID, Type Name, Book Title, Author, Publisher, Publication Date, ISBN, and Price. The order management module records each order's Order ID, Username, Sales, Order Date, and Shipping Date. Each order may also contain multiple order details, recording information such as Order Detail ID, Order ID, Book ID, and Quantity. Through the storage and association of this information, the system can effectively manage the related data of members, books, orders, and order details.

GOLD:
  Address(Address, Address_ID*, Postal_Code)  PK(Address_ID)
  Book(Author, Book_ID*, Book_Title, ISBN, Price, Publication_Date, Publisher, Type_Name)  PK(Book_ID)
  Member(Address_ID, Expenditure, Member_ID*, Name, Password, Points, Telephone, Username)  PK(Member_ID)  Address_ID->Address(Address_ID)
  Order(Member_ID, Order_Date, Order_ID*, Shipping_Date)  PK(Order_ID)  Member_ID->Member(Member_ID)
  Order_Detail(Book_ID*, Order_ID*, Quantity)  PK(Order_ID,Book_ID)  Book_ID->Book(Book_ID); Order_ID->Order(Order_ID)
GEN:
  Member(member_id*, username, password, name, address, postal_code, telephone, expenditure, points)  PK(member_id)
  Book(book_id*, type_name, book_title, author, publisher, publication_date, isbn, price)  PK(book_id); UQ(isbn)
  Order(order_id*, username, sales, order_date, shipping_date)  PK(order_id)
  OrderDetail(order_detail_id*, order_id, book_id, quantity)  PK(order_detail_id)  order_id->Order(order_id); book_id->Book(book_id)
MATCHED UNDER OTHER NAME: Member.address~Member.Address_ID, OrderDetail.book_id~Order_Detail.Book_ID, OrderDetail.order_id~Order_Detail.Order_ID, OrderDetail.quantity~Order_Detail.Quantity
ERRORS:
  67552f0b13602ec03b41aaa7#0 T Address(Address, Address_ID, Postal_Code)
  67552f0b13602ec03b41aaa7#1 C Order.Member_ID
  67552f0b13602ec03b41aaa7#2 R gold rule not enforced: PK OrderDetail(order_id,book_id)
  67552f0b13602ec03b41aaa7#3 R rule gold forbids: UQ Book(isbn)

## 17. 67552f0b13602ec03b41aa5a

Requirements:
1.User Information Management: Each registered user in the financial system has a unique user ID, username, password, phone number, associated unit, and role.
2.Financial Document Management: Collect and organize financial systems, accounting treatment FAQs, accounting practice tips, and other materials. Each financial document includes the document title, document number, issuing unit, issue date, document category, document level, validity status, remarks, document content, and attachment path. Administrators can perform operations on the document, recording the operation time and type.
3.Notification Management: Users can publish notifications. The content of the notification includes the notification content, issue date, and notification status.
4.Web System Configuration: Administrators can perform operations such as adding, modifying, or deleting database content. The configuration records the system name, database directory, data type, and file upload directory.

GOLD:
  User(Associated_Unit, Password, Phone_Number, Role, User_ID*, Username)  PK(User_ID)
  Financial_Document(Attachment_Path, Document_Category, Document_Content, Document_ID*, Document_Level, Document_Number, Document_Title, Issue_Date, Issuing_Unit, Remarks, Validity_Status)  PK(Document_ID)
  Notification(Issue_Date, Notification_Content, Notification_ID*, Notification_Status, Notification_Title, User_ID)  PK(Notification_ID)  User_ID->User(User_ID)
  System_Configuration(Admin_ID, Configuration_ID*, Data_Type, Database_Directory, File_Upload_Directory, System_Name)  PK(Configuration_ID)  Admin_ID->User(User_ID)
  Document_Management(Admin_ID*, Document_ID*, Operation_Time, Operation_Type)  PK(Admin_ID,Document_ID)  Admin_ID->User(User_ID); Document_ID->Financial_Document(Document_ID)
GEN:
  User(user_id*, username, password, phone_number, associated_unit, role)  PK(user_id)
  FinancialDocument(document_id*, document_title, document_number, issuing_unit, issue_date, document_category, document_level, validity_status, remarks, document_content, attachment_path)  PK(document_id)
  DocumentOperation(document_id*, operator_id*, operation_time*, operation_type)  PK(document_id,operator_id,operation_time)  document_id->FinancialDocument(document_id); operator_id->User(user_id)
  Notification(notification_id*, publisher_id, notification_content, issue_date, notification_status)  PK(notification_id)  publisher_id->User(user_id)
  SystemConfiguration(config_id*, system_name, database_directory, data_type, file_upload_directory)  PK(config_id)
MATCHED UNDER OTHER NAME: DocumentOperation.document_id~Document_Management.Document_ID, DocumentOperation.operation_time~Document_Management.Operation_Time, DocumentOperation.operation_type~Document_Management.Operation_Type, FinancialDocument.attachment_path~Financial_Document.Attachment_Path, FinancialDocument.document_category~Financial_Document.Document_Category, FinancialDocument.document_content~Financial_Document.Document_Content, FinancialDocument.document_id~Financial_Document.Document_ID, FinancialDocument.document_level~Financial_Document.Document_Level, FinancialDocument.document_number~Financial_Document.Document_Number, FinancialDocument.document_title~Financial_Document.Document_Title, FinancialDocument.issue_date~Financial_Document.Issue_Date, FinancialDocument.issuing_unit~Financial_Document.Issuing_Unit, FinancialDocument.remarks~Financial_Document.Remarks, FinancialDocument.validity_status~Financial_Document.Validity_Status, Notification.publisher_id~Notification.User_ID, SystemConfiguration.config_id~System_Configuration.Configuration_ID, SystemConfiguration.data_type~System_Configuration.Data_Type, SystemConfiguration.database_directory~System_Configuration.Database_Directory, SystemConfiguration.file_upload_directory~System_Configuration.File_Upload_Directory, SystemConfiguration.system_name~System_Configuration.System_Name
ERRORS:
  67552f0b13602ec03b41aa5a#0 C Notification.Notification_Title
  67552f0b13602ec03b41aa5a#1 C System_Configuration.Admin_ID
  67552f0b13602ec03b41aa5a#2 C Document_Management.Admin_ID

## 18. 67552f0a13602ec03b41a87e

The requirement analysis for a medical record management system is as follows: record basic information of doctors, including name, gender, telephone number, date of birth, age, department affiliation, and level. Record various medicines’ name, function, unit price, and inventory. Record basic information of patients, including name, gender, date of birth, age, phone, address, and emergency contact number; also, patient medication records need to be recorded, including Patient ID, Medicine ID, dosage, frequency of medication, precautions, and prescription time; in addition, consultation records including consultation time, diagnosis results, and treatment recommendations need to be recorded.

GOLD:
  Patient(Address, Age, Date_of_Birth, Emergency_Contact_Number, Gender, Name, Patient_ID*, Phone)  PK(Patient_ID)
  Doctor(Age, Date_of_Birth, Department_Affiliation, Doctor_ID*, Gender, Level, Name, Phone_Number)  PK(Doctor_ID)
  Medicine(Medicine_Function, Medicine_ID*, Medicine_Inventory, Medicine_Name, Medicine_Unit_Price)  PK(Medicine_ID)
  Consultation_Record(Consultation_Time*, Diagnosis_Results, Doctor_ID*, Patient_ID*, Treatment_Recommendations)  PK(Patient_ID,Doctor_ID,Consultation_Time)  Doctor_ID->Doctor(Doctor_ID); Patient_ID->Patient(Patient_ID)
  Patient_Medication_Record(Dosage, Frequency_of_Medication, Medicine_ID*, Patient_ID*, Precautions, Prescription_Time*)  PK(Patient_ID,Medicine_ID,Prescription_Time)  Medicine_ID->Medicine(Medicine_ID); Patient_ID->Patient(Patient_ID)
GEN:
  Doctor(doctor_id*, name, gender, telephone_number, date_of_birth, age, department, level)  PK(doctor_id)
  Medicine(medicine_id*, name, function, unit_price, inventory)  PK(medicine_id)
  Patient(patient_id*, name, gender, date_of_birth, age, phone, address, emergency_contact_number)  PK(patient_id)
  Medication_Record(patient_id*, medicine_id*, dosage, frequency, precautions, prescription_time*)  PK(patient_id,medicine_id,prescription_time)  patient_id->Patient(patient_id); medicine_id->Medicine(medicine_id)
  Consultation_Record(patient_id*, consultation_time*, diagnosis_result, treatment_recommendation)  PK(patient_id,consultation_time)  patient_id->Patient(patient_id)
MATCHED UNDER OTHER NAME: Consultation_Record.diagnosis_result~Consultation_Record.Diagnosis_Results, Consultation_Record.treatment_recommendation~Consultation_Record.Treatment_Recommendations, Doctor.department~Doctor.Department_Affiliation, Doctor.telephone_number~Doctor.Phone_Number, Medication_Record.dosage~Patient_Medication_Record.Dosage, Medication_Record.frequency~Patient_Medication_Record.Frequency_of_Medication, Medication_Record.medicine_id~Patient_Medication_Record.Medicine_ID, Medication_Record.patient_id~Patient_Medication_Record.Patient_ID, Medication_Record.precautions~Patient_Medication_Record.Precautions, Medication_Record.prescription_time~Patient_Medication_Record.Prescription_Time, Medicine.function~Medicine.Medicine_Function, Medicine.inventory~Medicine.Medicine_Inventory, Medicine.name~Medicine.Medicine_Name, Medicine.unit_price~Medicine.Medicine_Unit_Price
ERRORS:
  67552f0a13602ec03b41a87e#0 C Consultation_Record.Doctor_ID
  67552f0a13602ec03b41a87e#1 R rule gold forbids: PK Consultation_Record(patient_id,consultation_time)

## 19. 67552f0a13602ec03b41a7ba

The restaurant receives multiple orders, each of which has an order number, customer information, order time, and total amount. The order contains multiple dishes, each of which has a name and price. The restaurant needs to record the detailed information of each dish and the status of the order (such as received, prepared, and delivered).





GOLD:
  Customer(Customer_ID*, Name, Phone)  PK(Customer_ID)
  Dish(Dish_ID*, Name, Price)  PK(Dish_ID)
  Order(Customer_ID, Order_ID*, Order_status, Order_time, Total_amount)  PK(Order_ID)  Customer_ID->Customer(Customer_ID)
  Order_Details(Dish_ID*, Order_ID*, Quantity)  PK(Order_ID,Dish_ID)  Dish_ID->Dish(Dish_ID); Order_ID->Order(Order_ID)
GEN:
  customer(customer_id*, name, phone)  PK(customer_id)
  dish(dish_name*, price, description)  PK(dish_name)
  order(order_number*, customer_id, order_time, total_amount, status)  PK(order_number)  customer_id->customer(customer_id)
  order_dish(order_number*, dish_name*, quantity)  PK(order_number,dish_name)  order_number->order(order_number); dish_name->dish(dish_name)
MATCHED UNDER OTHER NAME: dish.dish_name~Dish.Name, order.order_number~Order.Order_ID, order.status~Order.Order_status, order_dish.order_number~Order_Details.Order_ID, order_dish.quantity~Order_Details.Quantity
ERRORS:
  67552f0a13602ec03b41a7ba#0 C Dish.Dish_ID
  67552f0a13602ec03b41a7ba#1 C Order_Details.Dish_ID
  67552f0a13602ec03b41a7ba#2 R rule gold forbids: PK dish(dish_name)

## 20. 67552f0a13602ec03b41a9bc

System Description
Describes a hospital management system.

Main functions of the system
1. Doctor management: including basic information of doctors (name, gender, title, date of birth, years of employment, work permit).
2. Department management: including basic information of departments (department name, personnel, department number, department phone number, department address).
3. Patient management: including basic information of patients (name, gender, age, contact information, diagnosis description, date of consultation).
4. Diagnosis and treatment management: including diagnosis and treatment information (case number, diagnosis and treatment content).
5. Ward management: including basic information of wards (ward number, number of beds, ward level).
6. Registration category management: including basic information of registration categories (category number, category name).
7. Drug management: including basic information of drugs (name, quantity, price, barcode).
8. Drug list management: including basic information of drug lists (drug list number, drug information).

GOLD:
  Department(Department_Address, Department_ID*, Department_Name, Department_Phone, Staff)  PK(Department_ID)
  Patient(Age, Contact_Information, Diagnosis_Description, Gender, Name, Patient_ID*, Visit_Date)  PK(Patient_ID)
  Ward(Number_of_Beds, Ward_Level, Ward_Number*)  PK(Ward_Number)
  Registration_Category(Category_ID*, Category_Name)  PK(Category_ID)
  Medicine(Barcode, Medicine_ID*, Name, Price, Quantity)  PK(Medicine_ID)
  Prescription(Medicine_Information, Prescription_ID*)  PK(Prescription_ID)
  Doctor(Date_of_Birth, Doctor_ID*, Gender, Name, Title, Work_Certificate, Years_of_Employment)  PK(Doctor_ID)
  Treatment(Case_Number*, Patient_ID, Treatment_Content)  PK(Case_Number)  Patient_ID->Patient(Patient_ID)
  Prescription_Medicine(Medicine_ID*, Prescription_ID*, Quantity)  PK(Prescription_ID,Medicine_ID)  Medicine_ID->Medicine(Medicine_ID); Prescription_ID->Prescription(Prescription_ID)
GEN:
  Doctor(doctor_id*, name, gender, title, date_of_birth, years_of_employment, work_permit)  PK(doctor_id)
  Department(department_number*, department_name, personnel, phone_number, address)  PK(department_number)
  Patient(patient_id*, name, gender, age, contact_information, diagnosis_description, date_of_consultation)  PK(patient_id)
  Diagnosis_Treatment(case_number*, diagnosis_and_treatment_content)  PK(case_number)
  Ward(ward_number*, number_of_beds, ward_level)  PK(ward_number)
  Registration_Category(category_number*, category_name)  PK(category_number)
  Drug(barcode*, name, quantity, price)  PK(barcode)
  Drug_List(drug_list_number*, drug_barcode*, drug_quantity)  PK(drug_list_number,drug_barcode)  drug_barcode->Drug(barcode)
MATCHED UNDER OTHER NAME: Department.address~Department.Department_Address, Department.department_number~Department.Department_ID, Department.personnel~Department.Staff, Department.phone_number~Department.Department_Phone, Diagnosis_Treatment.case_number~Treatment.Case_Number, Diagnosis_Treatment.diagnosis_and_treatment_content~Treatment.Treatment_Content, Doctor.work_permit~Doctor.Work_Certificate, Drug.barcode~Medicine.Barcode, Drug.name~Medicine.Name, Drug.price~Medicine.Price, Drug.quantity~Medicine.Quantity, Drug_List.drug_list_number~Prescription_Medicine.Medicine_ID, Drug_List.drug_quantity~Prescription_Medicine.Quantity, Patient.date_of_consultation~Patient.Visit_Date, Registration_Category.category_number~Registration_Category.Category_ID
ERRORS:
  67552f0a13602ec03b41a9bc#0 T Prescription(Medicine_Information, Prescription_ID)
  67552f0a13602ec03b41a9bc#1 C Medicine.Medicine_ID
  67552f0a13602ec03b41a9bc#2 C Treatment.Patient_ID
  67552f0a13602ec03b41a9bc#3 C Prescription_Medicine.Prescription_ID
  67552f0a13602ec03b41a9bc#4 R rule gold forbids: PK Drug(barcode)

## 21. 67552f0a13602ec03b41a877

Business Requirements Description:
This database can be used for an online seat reservation system, such as for cinemas, theaters, or conference halls. The system can record and manage seat information for different areas, including seat locations (X-coordinate, Y-coordinate, row, column), type, price, creation time, update time, etc. The system can mark the validity of seats using a flag field, such as whether a seat has been reserved or purchased. The system supports multiple seat layout templates, including template name and description, which are suitable for different occasions or time periods. Users have a unique ID, name, contact number, and email address. Users can query available seats based on seat location, type, price, etc. Users can select seats online for reservation or purchase, and the system will update the seat status accordingly.

GOLD:
  Seat_Template(description, template_ID*, template_name)  PK(template_ID)
  User(contact_number, email, name, user_ID*)  PK(user_ID)
  Seat(column, creation_time, flag, location_X, location_Y, price, reservedPurchasedUserID, row, seat_ID*, type, update_time)  PK(seat_ID)  reservedPurchasedUserID->User(user_ID)
  Seat_Template_Layout(occasion, seat_ID*, template_ID*, time_period)  PK(seat_ID,template_ID)  seat_ID->Seat(seat_ID); template_ID->Seat_Template(template_ID)
GEN:
  seat_layout_template(template_id*, template_name, description)  PK(template_id)
  seat(seat_id*, template_id, x_coordinate, y_coordinate, row, column, seat_type, price, creation_time, update_time, is_valid)  PK(seat_id)  template_id->seat_layout_template(template_id)
  user(user_id*, name, contact_number, email)  PK(user_id)
  reservation(user_id*, seat_id*, reservation_time*, status)  PK(user_id,seat_id,reservation_time)  user_id->user(user_id); seat_id->seat(seat_id)
MATCHED UNDER OTHER NAME: seat.seat_type~Seat.type, seat.x_coordinate~Seat.location_X, seat.y_coordinate~Seat.location_Y, seat_layout_template.description~Seat_Template.description, seat_layout_template.template_id~Seat_Template.template_ID, seat_layout_template.template_name~Seat_Template.template_name
ERRORS:
  67552f0a13602ec03b41a877#0 T Seat_Template_Layout(occasion, seat_ID, template_ID, time_period)
  67552f0a13602ec03b41a877#1 C Seat.flag
  67552f0a13602ec03b41a877#2 C Seat.reservedPurchasedUserID

## 22. 67552f0a13602ec03b41a90e

The system requirements analysis for managing customer evaluations and customer bank account information in an airline company is as follows:
Customer information management includes basic customer information such as user ID, name, and contact number.
Flight route management includes flight route ID, name, route, and time.
Customer evaluation management needs to record the customer ID, the evaluation content and score of the flight route. The flight route information is associated through AirlineID to ensure that each evaluation corresponds to a specific flight route. The customer information is associated through CustomerID to ensure that each evaluation corresponds to a specific customer.
Customer bank account management records the customer's bank account information, including account ID, account number, and balance. The customer information is associated through CustomerID to ensure that each bank account corresponds to a specific customer. At the same time, ensure the uniqueness of the account number to avoid duplication. 

GOLD:
  Customers_Table(CustomerID*, Name, Phone)  PK(CustomerID)
  Airlines_Table(AirlineID*, AirlineName, Route, Time)  PK(AirlineID)
  CustomerReviews_Table(AirlineID, CustomerID, ReviewContent, ReviewGrade, ReviewID*)  PK(ReviewID)
  CustomerBankAccounts_Table(AccountID*, AccountNumber, Balance, CustomerID)  PK(AccountID)
GEN:
  Customer(user_id*, name, contact_number)  PK(user_id)
  FlightRoute(route_id*, name, route, time)  PK(route_id)
  Evaluation(customer_id*, route_id*, content, score)  PK(customer_id,route_id)  customer_id->Customer(user_id); route_id->FlightRoute(route_id)
  BankAccount(account_id*, account_number, balance, customer_id)  PK(account_id); UQ(account_number)  customer_id->Customer(user_id)
MATCHED UNDER OTHER NAME: BankAccount.account_id~CustomerBankAccounts_Table.AccountID, BankAccount.account_number~CustomerBankAccounts_Table.AccountNumber, BankAccount.balance~CustomerBankAccounts_Table.Balance, BankAccount.customer_id~CustomerBankAccounts_Table.CustomerID, Customer.name~Customers_Table.Name, Customer.user_id~Customers_Table.CustomerID, Evaluation.content~CustomerReviews_Table.ReviewContent, Evaluation.customer_id~CustomerReviews_Table.CustomerID, Evaluation.route_id~CustomerReviews_Table.AirlineID, FlightRoute.name~Airlines_Table.AirlineName, FlightRoute.route~Airlines_Table.Route, FlightRoute.route_id~Airlines_Table.AirlineID, FlightRoute.time~Airlines_Table.Time
ERRORS:
  67552f0a13602ec03b41a90e#0 C Customers_Table.Phone
  67552f0a13602ec03b41a90e#1 C CustomerReviews_Table.ReviewGrade
  67552f0a13602ec03b41a90e#2 C CustomerReviews_Table.ReviewID
  67552f0a13602ec03b41a90e#3 R rule gold forbids: PK Evaluation(customer_id,route_id)
  67552f0a13602ec03b41a90e#4 R rule gold forbids: UQ BankAccount(account_number)
  67552f0a13602ec03b41a90e#5 R rule gold forbids: FK Evaluation(customer_id) -> Customer(user_id)
  67552f0a13602ec03b41a90e#6 R rule gold forbids: FK Evaluation(route_id) -> FlightRoute(route_id)
  67552f0a13602ec03b41a90e#7 R rule gold forbids: FK BankAccount(customer_id) -> Customer(user_id)

## 23. 67552f0a13602ec03b41a9d0

The system depicts a bank savings system

Main functions of the system
1 Customer management: including basic information of customers, such as name, address, phone number, ID number, etc.
2 Savings bank management: including basic information of savings banks, such as name, address, phone number, etc.
3 Deposit and withdrawal management: record customer deposit and withdrawal information, including deposit and withdrawal amount, expiration date, password, interest rate, type, etc.

GOLD:
  Customer(Address, Identity_Card_Number*, Name, Phone_Number)  PK(Identity_Card_Number)
  Savings_Institution(Address, Name, Phone_Number, Savings_Institution_ID*)  PK(Savings_Institution_ID)
  Transaction_Record(Identity_Card_Number*, Interest_Rate, Maturity_Date, Password, Savings_Institution_ID*, Transaction_Amount, Transaction_Time*, Type)  PK(Identity_Card_Number,Savings_Institution_ID,Transaction_Time)  Identity_Card_Number->Customer(Identity_Card_Number); Savings_Institution_ID->Savings_Institution(Savings_Institution_ID)
GEN:
  Customer(customer_id*, name, address, phone_number, id_number)  PK(customer_id)
  SavingsBank(bank_id*, name, address, phone_number)  PK(bank_id)
  Transaction(customer_id*, bank_id*, transaction_time*, amount, expiration_date, password, interest_rate, type)  PK(customer_id,bank_id,transaction_time)  customer_id->Customer(customer_id); bank_id->SavingsBank(bank_id)
MATCHED UNDER OTHER NAME: Customer.id_number~Customer.Identity_Card_Number, SavingsBank.address~Savings_Institution.Address, SavingsBank.name~Savings_Institution.Name, SavingsBank.phone_number~Savings_Institution.Phone_Number, Transaction.amount~Transaction_Record.Transaction_Amount, Transaction.bank_id~Transaction_Record.Identity_Card_Number, Transaction.interest_rate~Transaction_Record.Interest_Rate, Transaction.password~Transaction_Record.Password, Transaction.transaction_time~Transaction_Record.Transaction_Time, Transaction.type~Transaction_Record.Type
ERRORS:
  67552f0a13602ec03b41a9d0#0 C Savings_Institution.Savings_Institution_ID
  67552f0a13602ec03b41a9d0#1 C Transaction_Record.Maturity_Date
  67552f0a13602ec03b41a9d0#2 C Transaction_Record.Savings_Institution_ID
  67552f0a13602ec03b41a9d0#3 R gold rule not enforced: PK Customer(id_number)
  67552f0a13602ec03b41a9d0#4 R gold rule not enforced: FK Transaction(bank_id) -> Customer(id_number)

## 24. 67552f0a13602ec03b41a9d5

A library management system needs to record the following information:
The library has many readers, and the reader information includes the reader number, name, email, phone number, registration date and the last information update time.
The library's collection includes the book number, title, author, ISBN number, publication date, current inventory, book classification and the latest data update time.
The borrowing process is: after registering, readers can query the book inventory through the system, record the borrowing date for each borrowing, update the return date when returning, and automatically calculate the overdue fine amount if the return is overdue.
The same reader can borrow different books multiple times, and each book is allowed to be borrowed by different readers in a cycle. Each borrowing is allowed to be renewed three times and the renewal number is recorded.
The system needs to update the book inventory status in real time. When a book is borrowed, the inventory is deducted, and the inventory is restored after the book is returned. The latest modification time of the corresponding data must be updated for each operation.

GOLD:
  Reader(Reader_Email, Reader_ID*, Reader_Name, Reader_Phone, Registration_Date, Update_Time)  PK(Reader_ID)
  Book(Book_Author, Book_ID*, Book_ISBN, Book_Publication_Date, Book_Stock, Book_Title, Book_Type, Update_Time)  PK(Book_ID)
  Borrowing(Book_ID*, Borrow_Date*, Overdue_Fine, Reader_ID*, Renewal_Count, Return_Date)  PK(Reader_ID,Book_ID,Borrow_Date)  Book_ID->Book(Book_ID); Reader_ID->Reader(Reader_ID)
GEN:
  readers(reader_number*, name, email, phone_number, registration_date, last_update_time)  PK(reader_number)
  books(book_number*, title, author, isbn_number, publication_date, current_inventory, book_classification, last_update_time)  PK(book_number)
  borrowings(reader_number*, book_number*, borrowing_date*, return_date, overdue_fine, renewal_count, last_update_time)  PK(reader_number,book_number,borrowing_date)  reader_number->readers(reader_number); book_number->books(book_number)
MATCHED UNDER OTHER NAME: books.author~Book.Book_Author, books.book_classification~Book.Book_Type, books.book_number~Book.Book_ID, books.isbn_number~Book.Book_ISBN, books.last_update_time~Book.Update_Time, books.publication_date~Book.Book_Publication_Date, books.title~Book.Book_Title, borrowings.book_number~Borrowing.Book_ID, borrowings.borrowing_date~Borrowing.Borrow_Date, borrowings.overdue_fine~Borrowing.Overdue_Fine, borrowings.reader_number~Borrowing.Reader_ID, borrowings.renewal_count~Borrowing.Renewal_Count, borrowings.return_date~Borrowing.Return_Date, readers.email~Reader.Reader_Email, readers.last_update_time~Reader.Update_Time, readers.name~Reader.Reader_Name, readers.phone_number~Reader.Reader_Phone, readers.reader_number~Reader.Reader_ID, readers.registration_date~Reader.Registration_Date
ERRORS:
  67552f0a13602ec03b41a9d5#0 C Book.Book_Stock

## 25. 67552f0a13602ec03b41a8a6

Design and implement a database management system for an enterprise-level natural language processing (NLP) platform, which shall support:

Company management (store basic company information, authorization tokens and their hash values, record creation and modification timestamps),      

User management (store detailed user information, password salt values and their hash values, manage permissions and record creation and modification timestamps),

Request processing log recording (store request ID, user ID, status, timestamp, request data, compression results and probe information),

and User feedback management (store rating, comments and creation timestamp).

GOLD:
  Company(Authorization_Token, Company_ID*, Company_Name, Creation_Time, Modification_Time, Token_Hash_Value)  PK(Company_ID)
  User(Company_ID, Creation_Time, Modification_Time, Password_Hash_Value, Password_Salt_Value, Permission_Level, User_ID*, User_Name)  PK(User_ID)  Company_ID->Company(Company_ID)
  Request_Log(Compression_Result, Probe_Information, Request_Data, Request_ID*, Status, Timestamp, User_ID)  PK(Request_ID)  User_ID->User(User_ID)
  User_Feedback(Comment, Creation_Time, Feedback_ID*, Rating, User_ID)  PK(Feedback_ID)  User_ID->User(User_ID)
GEN:
  company(company_id*, company_name, auth_token, token_hash, created_at, modified_at)  PK(company_id)
  user(user_id*, username, password_salt, password_hash, permissions, created_at, modified_at)  PK(user_id)
  request_log(request_id*, user_id, status, timestamp, request_data, compression_result, probe_info)  PK(request_id)  user_id->user(user_id)
  feedback(user_id*, request_id*, rating, comment, created_at)  PK(user_id,request_id)  user_id->user(user_id); request_id->request_log(request_id)
MATCHED UNDER OTHER NAME: company.auth_token~Company.Authorization_Token, company.token_hash~Company.Token_Hash_Value, feedback.comment~User_Feedback.Comment, feedback.rating~User_Feedback.Rating, feedback.request_id~User_Feedback.Feedback_ID, feedback.user_id~User_Feedback.User_ID, request_log.probe_info~Request_Log.Probe_Information, user.password_hash~User.Password_Hash_Value, user.password_salt~User.Password_Salt_Value, user.permissions~User.Permission_Level, user.username~User.User_Name
ERRORS:
  67552f0a13602ec03b41a8a6#0 C Company.Creation_Time
  67552f0a13602ec03b41a8a6#1 C Company.Modification_Time
  67552f0a13602ec03b41a8a6#2 C User.Company_ID
  67552f0a13602ec03b41a8a6#3 C User.Creation_Time
  67552f0a13602ec03b41a8a6#4 C User.Modification_Time
  67552f0a13602ec03b41a8a6#5 C User_Feedback.Creation_Time
  67552f0a13602ec03b41a8a6#6 R gold rule not enforced: PK feedback(request_id)
  67552f0a13602ec03b41a8a6#7 R rule gold forbids: FK feedback(request_id) -> request_log(request_id)

## 26. 67552f0b13602ec03b41aa22

System Requirements Function Description

Front-end Function
1: User Login: Freshmen log in through the WeChat applet. Each user needs to record the student number, student name, student gender, student class, student branch, and student dormitory.
2: View school information: Freshmen can view the school's introduction, facilities and other information. The school needs to record the school number, school name, school introduction, and school facilities.
3: View branch information: Freshmen can view the detailed information of their branch. The branch needs to record the branch number, branch name, and branch introduction.
4: View class information: Freshmen can view their own class information. The class needs to record the class number, class name, and class introduction.
5: View teacher information: Freshmen can view the detailed information of the class teacher. The teacher needs to record the teacher number, teacher name, teacher title, and teacher profile.
6: View course information: Freshmen can view the course information of their own class. The course needs to record the course number, course name, course description, and course credits.
7: View dormitory arrangement information: Freshmen can view their own dormitory allocation. Dormitory information includes dormitory number, dormitory building, dormitory room number, and number of dormitory beds.
8: View the course schedule: New students can view their own course schedule.

Background functions
1: Add school information: Administrators can add or modify the basic information of the school.
2: Add branch information: Administrators can add or modify branch information.
3: Add class information: Administrators can add or modify class information.
4: Add teacher information: Administrators can add or modify teacher information.
5: Add course information: Administrators can add or modify course information.
6: Add student information: Administrators can add or modify student information.
7: Add dormitory information: Administrators can add or modify dormitory information.
8: Add course schedule information: Administrators can add or modify course schedule information.

GOLD:
  School(School_Facilities, School_ID*, School_Introduction, School_Name)  PK(School_ID)
  Department(Department_ID*, Department_Introduction, Department_Name)  PK(Department_ID)
  Class(Class_ID*, Class_Introduction, Class_Name)  PK(Class_ID)
  Teacher(Teacher_ID*, Teacher_Introduction, Teacher_Name, Teacher_Title)  PK(Teacher_ID)
  Course(Course_Credits, Course_Description, Course_ID*, Course_Name)  PK(Course_ID)
  Dormitory(Dormitory_Bed_Count, Dormitory_Building, Dormitory_ID*, Dormitory_Room_Number)  PK(Dormitory_ID)
  Course_Schedule(Class_Location, Class_Time, Course_ID*, Teacher_ID*)  PK(Teacher_ID,Course_ID)  Course_ID->Course(Course_ID); Teacher_ID->Teacher(Teacher_ID)
  Student(Student_Class, Student_Department, Student_Dormitory, Student_Gender, Student_ID*, Student_Name)  PK(Student_ID)  Student_Class->Class(Class_ID); Student_Department->Department(Department_ID); Student_Dormitory->Dormitory(Dormitory_ID)
GEN:
  student(student_number*, student_name, student_gender, student_class, student_branch, student_dormitory)  PK(student_number)  student_class->class(class_number); student_branch->branch(branch_number); student_dormitory->dormitory(dormitory_number)
  school(school_number*, school_name, school_introduction, school_facilities)  PK(school_number)
  branch(branch_number*, branch_name, branch_introduction)  PK(branch_number)
  class(class_number*, class_name, class_introduction)  PK(class_number)
  teacher(teacher_number*, teacher_name, teacher_title, teacher_profile)  PK(teacher_number)
  course(course_number*, course_name, course_description, course_credits)  PK(course_number)
  dormitory(dormitory_number*, dormitory_building, dormitory_room_number, dormitory_bed_count)  PK(dormitory_number)
  course_schedule(student_number*, course_number*)  PK(student_number,course_number)  student_number->student(student_number); course_number->course(course_number)
MATCHED UNDER OTHER NAME: branch.branch_introduction~Department.Department_Introduction, branch.branch_name~Department.Department_Name, branch.branch_number~Department.Department_ID, class.class_number~Class.Class_ID, course.course_number~Course.Course_ID, course_schedule.course_number~Course_Schedule.Course_ID, course_schedule.student_number~Course_Schedule.Teacher_ID, dormitory.dormitory_number~Dormitory.Dormitory_ID, school.school_number~School.School_ID, student.student_branch~Student.Student_Department, student.student_number~Student.Student_ID, teacher.teacher_number~Teacher.Teacher_ID, teacher.teacher_profile~Teacher.Teacher_Introduction
ERRORS:
  67552f0b13602ec03b41aa22#0 C Course_Schedule.Class_Location
  67552f0b13602ec03b41aa22#1 C Course_Schedule.Class_Time
  67552f0b13602ec03b41aa22#2 R gold rule not enforced: FK course_schedule(student_number) -> teacher(teacher_number)
  67552f0b13602ec03b41aa22#3 R rule gold forbids: FK course_schedule(student_number) -> student(student_number)

## 27. 67552f0a13602ec03b41a7bd

The restaurant receives customer feedback. Each feedback item has a Feedback ID, Customer Information, Feedback Content, Feedback Time, and Processing Status (such as Processed or Unprocessed). The restaurant needs to record the detailed information and processing status of each feedback item.


GOLD:
  Customer(Customer_ID*, Name, Phone_Number)  PK(Customer_ID)
  Feedback(Customer_ID, Feedback_Content, Feedback_ID*, Feedback_Time, Processing_Status)  PK(Feedback_ID)  Customer_ID->Customer(Customer_ID)
GEN:
  feedback(feedback_id*, customer_information, feedback_content, feedback_time, processing_status)  PK(feedback_id)
MATCHED UNDER OTHER NAME: feedback.customer_information~Feedback.Customer_ID
ERRORS:
  67552f0a13602ec03b41a7bd#0 T Customer(Customer_ID, Name, Phone_Number)

## 28. 67552f0a13602ec03b41a9fb

The system is a user-article sharing forum with the following features:
1.User Interaction Features:
Each user has a unique User ID, Username, Password, Registration Time, Last Login Time, and Role.
A user can participate in multiple activities, engage in video interviews, and comment or recommend books and articles.
2.Content Management:
The system manages several books and articles.
Book Information: Each book has a Book ID, Title, Author, and Description.
Article Information: Each article has an Article ID, Title, Content, Author, and Publish Time.
Activity Information: Each activity has an Activity ID, Activity Name, Activity Time, and Description.
Video Interview Information: Each video interview has a Video ID, Title, Video Link, and Publish Time.
3.Activity Management:
The system can organize source code reading activities, record activity names, times, and descriptions.
Users can participate in multiple activities.
The system also handles lottery activities, recording winner information and awarding gifts.

GOLD:
  User(Last_Login_Time, Password, Registration_Time, Role, User_ID*, Username)  PK(User_ID)
  Article(Article_ID*, Author, Content, Publish_Time, Title)  PK(Article_ID)
  Book(Author, Book_Description, Book_ID*, Title)  PK(Book_ID)
  Activity(Activity_Description, Activity_ID*, Activity_Name, Activity_Time)  PK(Activity_ID)
  Video_Interview(Publish_Time, Title, Video_ID*, Video_Link)  PK(Video_ID)
  User_Comments(Article_ID*, Comment_Content, Comment_Time, User_ID*)  PK(User_ID,Article_ID)  Article_ID->Article(Article_ID); User_ID->User(User_ID)
  Book_Recommendation(Book_ID*, Book_Review, Recommendation_Reason, Recommendation_Time, Recommender_ID*)  PK(Book_ID,Recommender_ID)  Book_ID->Book(Book_ID); Recommender_ID->User(User_ID)
  Activity_Lottery(Activity_ID*, Prize_Name, Winner_ID*)  PK(Activity_ID,Winner_ID)  Activity_ID->Activity(Activity_ID); Winner_ID->User(User_ID)
  User_Activity_Participation(Activity_ID*, Participation_Time, User_ID*)  PK(User_ID,Activity_ID)  Activity_ID->Activity(Activity_ID); User_ID->User(User_ID)
GEN:
  User(user_id*, username, password, registration_time, last_login_time, role)  PK(user_id)
  Book(book_id*, title, author, description)  PK(book_id)
  Article(article_id*, title, content, author, publish_time)  PK(article_id)
  Activity(activity_id*, activity_name, activity_time, description)  PK(activity_id)
  Video_Interview(video_id*, title, video_link, publish_time)  PK(video_id)
  User_Activity_Participation(user_id*, activity_id*)  PK(user_id,activity_id)  user_id->User(user_id); activity_id->Activity(activity_id)
  User_Comment(user_id*, content_id*, content_type*, comment_time*, comment_text)  PK(user_id,content_id,content_type,comment_time)  user_id->User(user_id)
  User_Recommendation(user_id*, content_id*, content_type*, recommend_time*)  PK(user_id,content_id,content_type,recommend_time)  user_id->User(user_id)
  Lottery_Winner(activity_id*, user_id*, gift)  PK(activity_id,user_id)  activity_id->Activity(activity_id); user_id->User(user_id)
MATCHED UNDER OTHER NAME: Activity.description~Activity.Activity_Description, Book.description~Book.Book_Description, Lottery_Winner.activity_id~Activity_Lottery.Activity_ID, Lottery_Winner.user_id~Activity_Lottery.Winner_ID, User_Comment.comment_time~User_Comments.Comment_Time, User_Comment.content_id~User_Comments.Comment_Content, User_Comment.user_id~User_Comments.User_ID, User_Recommendation.content_id~Book_Recommendation.Book_ID, User_Recommendation.recommend_time~Book_Recommendation.Recommendation_Time
ERRORS:
  67552f0a13602ec03b41a9fb#0 C User_Comments.Article_ID
  67552f0a13602ec03b41a9fb#1 C Book_Recommendation.Book_Review
  67552f0a13602ec03b41a9fb#2 C Book_Recommendation.Recommendation_Reason
  67552f0a13602ec03b41a9fb#3 C Book_Recommendation.Recommender_ID
  67552f0a13602ec03b41a9fb#4 C Activity_Lottery.Prize_Name
  67552f0a13602ec03b41a9fb#5 C User_Activity_Participation.Participation_Time
  67552f0a13602ec03b41a9fb#6 R gold rule not enforced: FK User_Recommendation(content_id) -> Book(book_id)

## 29. 67552f0b13602ec03b41aa2e

The database is a venue management system with primary functions of managing venues, users, equipment, reservations, and venue evaluations. The system allows users to reserve venues, assess venue facilities, and record equipment usage. The database includes the following main tables:

Records the basic information of venues, including venue name, type, area, address, and more. Key fields include: Venue ID, Name, Type, Area Size, Address, Status, Creation Time, Last Maintenance Time, Maximum Capacity. This data is used to manage the basic information of all venues.

Records all user information in the system, including user name, phone number, email, and more. Key fields include: User ID, Name, Phone Number, Email, Creation Time. This data is used to manage the identity information of system users.

Records equipment information related to venues, including equipment name, start usage time, last maintenance time, and the venue to which the equipment belongs. Key fields include: Equipment ID, Equipment Name, Start Usage Time, Last Maintenance Time, Venue ID. This data is used to manage the basic condition of equipment within venues.

Records user reservation information for venues, including reservation time, status, and reservation cancellation time. Key fields include: User ID, Venue ID, Start Time, End Time, Reservation Status, Reservation Success Time, Reservation Cancellation Time. This data is used to manage users' venue reservation records.

Records user evaluations of venues, including evaluation content and rating. Key fields include: User ID, Venue ID, Evaluation Time, Evaluation Content, Rating. This data is used to manage user feedback information on venues.

GOLD:
  Venue(Address, Area_Size, Creation_Time, Last_Maintenance_Time, Maximum_Capacity, Name, Status, Type, Venue_ID*)  PK(Venue_ID)
  User(Creation_Time, Email, Name, Phone_Number, User_ID*)  PK(User_ID)
  Equipment(Equipment_ID*, Equipment_Name, Last_Maintenance_Time, Start_Usage_Time, Venue_ID)  PK(Equipment_ID)  Venue_ID->Venue(Venue_ID)
  Venue_Reservation(End_Time, Reservation_Cancellation_Time, Reservation_Status, Reservation_Success_Time*, Start_Time, User_ID*, Venue_ID*)  PK(User_ID,Venue_ID,Reservation_Success_Time)  User_ID->User(User_ID); Venue_ID->Venue(Venue_ID)
  Venue_Evaluation(Evaluation_Content, Evaluation_Time*, Rating, User_ID*, Venue_ID*)  PK(User_ID,Venue_ID,Evaluation_Time)  User_ID->User(User_ID); Venue_ID->Venue(Venue_ID)
GEN:
  venues(venue_id*, name, type, area_size, address, status, creation_time, last_maintenance_time, maximum_capacity)  PK(venue_id)
  users(user_id*, name, phone_number, email, creation_time)  PK(user_id)
  equipment(equipment_id*, equipment_name, start_usage_time, last_maintenance_time, venue_id)  PK(equipment_id)  venue_id->venues(venue_id)
  reservations(user_id*, venue_id*, start_time*, end_time, reservation_status, reservation_success_time, reservation_cancellation_time)  PK(user_id,venue_id,start_time)  user_id->users(user_id); venue_id->venues(venue_id)
  evaluations(user_id*, venue_id*, evaluation_time*, evaluation_content, rating)  PK(user_id,venue_id,evaluation_time)  user_id->users(user_id); venue_id->venues(venue_id)
MATCHED UNDER OTHER NAME: evaluations.evaluation_content~Venue_Evaluation.Evaluation_Content, evaluations.evaluation_time~Venue_Evaluation.Evaluation_Time, evaluations.rating~Venue_Evaluation.Rating, evaluations.user_id~Venue_Evaluation.User_ID, evaluations.venue_id~Venue_Evaluation.Venue_ID, reservations.end_time~Venue_Reservation.End_Time, reservations.reservation_cancellation_time~Venue_Reservation.Reservation_Cancellation_Time, reservations.reservation_status~Venue_Reservation.Reservation_Status, reservations.reservation_success_time~Venue_Reservation.Reservation_Success_Time, reservations.start_time~Venue_Reservation.Start_Time, reservations.user_id~Venue_Reservation.User_ID, reservations.venue_id~Venue_Reservation.Venue_ID, users.creation_time~User.Creation_Time, users.email~User.Email, users.name~User.Name, users.phone_number~User.Phone_Number, users.user_id~User.User_ID, venues.address~Venue.Address, venues.area_size~Venue.Area_Size, venues.creation_time~Venue.Creation_Time, venues.last_maintenance_time~Venue.Last_Maintenance_Time, venues.maximum_capacity~Venue.Maximum_Capacity, venues.name~Venue.Name, venues.status~Venue.Status, venues.type~Venue.Type, venues.venue_id~Venue.Venue_ID
ERRORS:
  67552f0b13602ec03b41aa2e#0 R gold rule not enforced: PK reservations(user_id,venue_id,reservation_success_time)
  67552f0b13602ec03b41aa2e#1 R rule gold forbids: PK reservations(user_id,venue_id,start_time)

## 30. 67552f0a13602ec03b41a9d4

The e-commerce system business requirement description: A certain e-commerce system needs to manage users, products, shopping carts, and orders, covering the basic processes of registration, shopping, and order placement. The system requires storing user ID, username, password, and email information during user registration. The system provides multiple products and needs to record the product ID, name, price, inventory quantity, and a simple description for users to browse and select. The shopping cart records the correspondence between users and selected products, including the product quantity. After confirming the purchase, the user can submit an order. The order shall include the creation time, order status (such as pending payment, paid, etc.), and specific product details (product ID, quantity, unit price, etc.) for the system to perform subsequent processing.

GOLD:
  User(Email, Password, User_ID*, User_Name)  PK(User_ID)
  Product(Name, Price, Product_ID*, Simple_Description, Stock)  PK(Product_ID)
  Cart(Cart_ID*, Creation_Time, Owner_User_ID)  PK(Cart_ID)  Owner_User_ID->User(User_ID)
  Order(Order_Number*, Order_Status, Order_Time, Ordering_User)  PK(Order_Number)  Ordering_User->User(User_ID)
  Cart_Details(Cart_ID*, Product_ID*, Quantity)  PK(Cart_ID,Product_ID)  Cart_ID->Cart(Cart_ID); Product_ID->Product(Product_ID)
  Order_Details(Order_Number*, Product_ID*, Quantity)  PK(Order_Number,Product_ID)  Order_Number->Order(Order_Number); Product_ID->Product(Product_ID)
GEN:
  users(user_id*, username, password, email)  PK(user_id)
  products(product_id*, name, price, inventory_quantity, description)  PK(product_id)
  shopping_cart(user_id*, product_id*, quantity)  PK(user_id,product_id)  user_id->users(user_id); product_id->products(product_id)
  orders(order_id*, user_id, creation_time, status)  PK(order_id)  user_id->users(user_id)
  order_items(order_id*, product_id*, quantity, unit_price)  PK(order_id,product_id)  order_id->orders(order_id); product_id->products(product_id)
MATCHED UNDER OTHER NAME: order_items.order_id~Cart_Details.Cart_ID, order_items.product_id~Cart_Details.Product_ID, order_items.quantity~Cart_Details.Quantity, orders.order_id~Order.Order_Number, orders.status~Order.Order_Status, products.description~Product.Simple_Description, products.name~Product.Name, products.price~Product.Price, products.product_id~Product.Product_ID, shopping_cart.product_id~Cart.Cart_ID, shopping_cart.user_id~Cart.Owner_User_ID, users.email~User.Email, users.password~User.Password, users.user_id~User.User_ID, users.username~User.User_Name
ERRORS:
  67552f0a13602ec03b41a9d4#0 T Order_Details(Order_Number, Product_ID, Quantity)
  67552f0a13602ec03b41a9d4#1 C Product.Stock
  67552f0a13602ec03b41a9d4#2 C Cart.Creation_Time
  67552f0a13602ec03b41a9d4#3 C Order.Order_Time
  67552f0a13602ec03b41a9d4#4 C Order.Ordering_User
  67552f0a13602ec03b41a9d4#5 R gold rule not enforced: PK shopping_cart(product_id)
  67552f0a13602ec03b41a9d4#6 R gold rule not enforced: FK order_items(order_id) -> shopping_cart(product_id)
  67552f0a13602ec03b41a9d4#7 R rule gold forbids: FK shopping_cart(product_id) -> products(product_id)
  67552f0a13602ec03b41a9d4#8 R rule gold forbids: FK order_items(order_id) -> orders(order_id)
