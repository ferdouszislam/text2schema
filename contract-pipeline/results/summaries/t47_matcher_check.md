# T47 strict gold pass by embedding threshold of the column matcher

| run | split | items | strict at 0.7 | strict at 0.6 |
|---|---|---|---|---|
| final-c2_f2 | tune | 100 | 0.150 | 0.170 |
| final-c2_f2 | held-out | 281 | 0.149 | 0.160 |
| final-c5-base | tune | 100 | 0.150 | 0.170 |
| final-c5-base | held-out | 281 | 0.146 | 0.157 |
| final-c5-gepa | tune | 100 | 0.170 | 0.220 |
| final-c5-gepa | held-out | 281 | 0.178 | 0.185 |
| final-c3 | tune | 100 | 0.810 | 0.810 |
| final-c3 | held-out | 281 | 0.690 | 0.690 |

Pairs added at 0.6, final-c5-gepa, tuning split:

- 67552f0a13602ec03b41a798 (strict fail -> pass): Service_Plan.included_services ~ Service_Plan.Service_Content
- 67552f0a13602ec03b41a7ba: order_dish.dish_name ~ Order_Details.Dish_ID
- 67552f0a13602ec03b41a7d5: customer_evaluation.satisfaction_score ~ Task_Record.Customer_Evaluation; customer_evaluation.task_id ~ Task_Record.Task_ID; product.price ~ Salesperson.Age; product.product_name ~ Salesperson.Name; sales_personnel.personnel_id ~ Performance_Evaluation.Salesperson_ID; sales_personnel.team_id ~ Performance_Evaluation.Evaluation_ID
- 67552f0a13602ec03b41a80d (strict fail -> pass): ad_slot.slot_id ~ Broadcast_Record.Time_Slot
- 67552f0a13602ec03b41a838 (strict fail -> pass): maintenance_event.event_time ~ Facility_Maintenance_Table.maintenance_time
- 67552f0a13602ec03b41a83e: employee.contact_info ~ Working_Employees.Email
- 67552f0a13602ec03b41a877: reservation.reservation_time ~ Seat_Template_Layout.time_period; reservation.seat_id ~ Seat_Template_Layout.seat_ID; reservation.user_id ~ Seat_Template_Layout.template_ID
- 67552f0a13602ec03b41a8a6: company.created_at ~ Company.Creation_Time; company.modified_at ~ Company.Modification_Time; feedback.created_at ~ User_Feedback.Creation_Time; user.created_at ~ User.Creation_Time; user.modified_at ~ User.Modification_Time
- 67552f0a13602ec03b41a8aa: evaluation_record.cost_effectiveness_score ~ Technical_solution_evaluation.Evaluation_indicators
- 67552f0a13602ec03b41a8ba: users.created_at ~ User.Creation_time
- 67552f0a13602ec03b41a8d1: Channel.app_id ~ Channel_Table.Belonging_Application
- 67552f0a13602ec03b41a906: users.personal_info ~ User.Phone
- 67552f0a13602ec03b41a90d: addresses.created_at ~ Address.Creation_Time; addresses.deleted_at ~ Address.Deletion_Time; customers.created_at ~ Customer.Creation_Time; customers.deleted_at ~ Customer.Deletion_Time; orders.created_at ~ Order.Creation_Time; orders.deleted_at ~ Order.Deletion_Time; products.created_at ~ Product.Creation_Time; products.deleted_at ~ Product.Deletion_Time
- 67552f0a13602ec03b41a90e: Customer.contact_number ~ Customers_Table.Phone; Evaluation.score ~ CustomerReviews_Table.ReviewGrade
- 67552f0a13602ec03b41a91b: subscriptions.cycle_type ~ User_Subscribed_Products.Validity_Type
- 67552f0a13602ec03b41a928: bet.bet_id ~ Bettor_Betting_Race.Betting_Time
- 67552f0a13602ec03b41a938 (strict fail -> pass): log.modification_time ~ Log.Log_Last_Modified_Time
- 67552f0a13602ec03b41a93d: staff.role ~ Staff.Position
- 67552f0a13602ec03b41a95e: Match.match_result ~ Match.Match_ID
- 67552f0a13602ec03b41a983: Demands.budget_max ~ Demands.Demand_Budget; Demands.preferred_location ~ Demands.Demand_Location; Demands.property_type_req ~ Demands.Demand_Type; Houses.address ~ Houses.Property_Location
- 67552f0a13602ec03b41a9b7: Message.read_status ~ Message.Read_Flag
- 67552f0a13602ec03b41a9bc: Drug_List.drug_list_number ~ Prescription.Prescription_ID; Drug_List.drug_quantity ~ Prescription.Medicine_Information
- 67552f0a13602ec03b41a9d0: SavingsBank.bank_id ~ Savings_Institution.Savings_Institution_ID; Transaction.customer_id ~ Transaction_Record.Savings_Institution_ID; Transaction.expiration_date ~ Transaction_Record.Maturity_Date
- 67552f0a13602ec03b41a9d4: order_items.order_id ~ Order_Details.Order_Number; order_items.product_id ~ Order_Details.Product_ID; order_items.quantity ~ Order_Details.Quantity; orders.creation_time ~ Order.Order_Time; orders.user_id ~ Order.Ordering_User; shopping_cart.product_id ~ Cart_Details.Product_ID; shopping_cart.quantity ~ Cart_Details.Quantity; shopping_cart.user_id ~ Cart_Details.Cart_ID
- 67552f0a13602ec03b41a9d6: StudentDormitory.dormitory_number ~ Team_membership.Team_ID; StudentDormitory.student_id ~ Team_membership.Student_ID
- 67552f0a13602ec03b41a9fb: Lottery_Winner.gift ~ Activity_Lottery.Prize_Name; User_Comment.content_type ~ User_Comments.Article_ID; User_Recommendation.user_id ~ Book_Recommendation.Recommender_ID
- 67552f0a13602ec03b41aa04: properties.updated_at ~ Property.Property_Update_Time; transactions.updated_at ~ Rental_Transaction_Record.Transaction_Update_Time; users.created_at ~ User.Account_Creation_Time; users.updated_at ~ User.Account_Update_Time
- 67552f0b13602ec03b41aa3d: celestial_body.body_id ~ Celestial_body.Celestial_ID; mission.mission_id ~ Exploration_mission.Celestial_ID
- 67552f0b13602ec03b41aa5a: DocumentOperation.operator_id ~ Document_Management.Admin_ID
- 67552f0b13602ec03b41aaa7: Order.username ~ Order.Member_ID
- 67552f0b13602ec03b41aab0 (strict fail -> pass): VitalSignDefinition.sign_name ~ Vital_signs.Feature_name; VitalSignLog.sign_name ~ Monitoring.Feature_name
- 67552f0b13602ec03b41aab6: OrderItem.book_id ~ Purchase.ISBN
- 67552f0b13602ec03b41aaba: Donor.contact_details ~ Donor.Phone; Fundraising_Event.location ~ Fundraising_Event.Event_Address
