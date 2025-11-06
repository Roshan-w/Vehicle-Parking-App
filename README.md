# vehicle-parking-app-v1
It is a multi-user app that manages different parking lots, parking spots and parked vehicles for 4 wheelers.
Admin: 
The app allows admin to add parking lots and makes changes in them like updating the total spots in a lot,etc.
It also allows the admin to view Users and summary of Parking Spot Status and revenue from each parking lot. 
The admin can also search for a paricular user or parking lot based on different search by options .

User: 
User can search a parking lot based on Prime Location ,Address and pincode; then user can book a spot in the parking lot. 
User can  view the recent parking on the home page , where he can see all the parking history and there only he will find a option to release the parking spot.
User can also see the Summary i.e, Reservation Status and his Spendings per Parking lot.

**HOW TO RUN** 

1. Install Python(preferably version 3.13) if not installed.
2. Set up virtual environment: 
   cd "path of project"
   python -m venv venv 

3. Activate virtual enviroment: 
    .\venv\Scripts\activate

4. Install required packages mentioned in requirements.txt 
   pip install -r requirements.txt 

5. Run the app: 
    python app.py

