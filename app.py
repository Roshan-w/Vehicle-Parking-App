from flask import render_template,request,redirect,session,url_for,flash
from datetime import datetime
import math
from models.models import User,Reservation,Parking_lot,Parking_spot
from config import app,db



def admin_data():
    already_exist=User.query.filter_by(is_he_admin=True).first()

    if not already_exist:
        admin=User(username='admin',password='admin@0207',fullname='admin',user_address='IITM',pincode='443101',is_he_admin=True)
        db.session.add(admin)
        db.session.commit()
        print("Admin added to db")

    else: 
        print("Admin already exists")


@app.route('/',methods=['GET','POST'])
def login():
    if request.method=='GET':
        return render_template('login.html')
    else:
        username=request.form.get('username')
        password=request.form.get('password')
        print(username,password)
        user_valid=User.query.filter_by(username=username).first()
        
        if user_valid:
            if user_valid.password==password:
                session['username'] = username

                if username=='admin':
                    return redirect('/admin/admin_home_navigate')
                else: 
                    return redirect(url_for('user_home') )                                
            else: 
                return render_template('login.html',error="Incorrect password")
        else:
            return render_template('login.html',error="Incorrect username")

         

@app.route('/signup', methods=['GET','POST'])
def signup():
    if request.method=='GET':
        return render_template('signup.html')
    else: 
        username=request.form['username']
        password=request.form['password']
        fullname=request.form['fullname']
        user_address=request.form['user_address']
        pincode=request.form['pincode']
        user_exist=User.query.filter_by(username=username).first()

        if user_exist:
            return render_template('signup.html',error="user already exists, Use different username")
        
        elif username==''or password==''or fullname=='' or user_address=='' or pincode=='':
            return render_template('signup.html')
    
    
        else: 
            new_user=User(username=username,password=password,fullname=fullname,user_address=user_address,pincode=pincode)
            db.session.add(new_user)
            db.session.commit()
            print("User Created")
            return redirect('/')


@app.route('/admin/admin_home_navigate')
def admin_home_navigate():
    lots=Parking_lot.query.all()
    if 'username' in session:
        username = session['username']
        admin=User.query.filter_by(username=username).first()
        name=admin.fullname
        
        return render_template('admin_home.html',username=name,lots=lots)
    else:
        return redirect(url_for('login'))

@app.route('/admin/add_lot',methods=['GET','POST'])
def add_lot():
    if request.method=='GET':
        return render_template('add_lot.html')
    else:
        prime_location=request.form['prime_location']
        price=request.form['price']
        address=request.form['address']
        pincode=request.form['pincode']
        max_spots=request.form['max_spots']

        if prime_location==''or price=='' or address=='' or pincode=='' or max_spots=='':
            return redirect('/add_lot')
        
        else: 
            new_lot=Parking_lot(prime_location=prime_location,price=price,address=address,pincode=pincode,max_spots=max_spots)
            db.session.add(new_lot)
            db.session.commit()
            for i in range(int(max_spots)):
                spot = Parking_spot(lot_id=new_lot.id, status='A')
                db.session.add(spot)

            db.session.commit()
            print(f"Lot added successfully with {max_spots} spots")
  
            return redirect('/admin/admin_home_navigate')
        
@app.route('/admin/view_spots/<int:lot_id>')
def view_spots(lot_id):
    lot = Parking_lot.query.get_or_404(lot_id)
    spots = Parking_spot.query.filter_by(lot_id=lot_id).all()
    return render_template('admin_view_spots.html', lot=lot, spots=spots)

@app.route('/admin/view_spot_details<int:spot_id>')
def view_spot_details(spot_id):
    spot=Reservation.query.filter_by(spot_id=spot_id).first()
    lot=Parking_spot.query.filter_by(id=spot_id).first()
    user=User.query.filter_by(id=spot.user_id).first()
    if spot.leaving_time!=None:
        time=spot.leaving_time - spot.parking_time 
        time_in_hour=max(1,math.ceil(time.total_seconds()/3600))
        cost=spot.cost * time_in_hour
    else:
        current_time=datetime.now()
        time=current_time - spot.parking_time 
        time_in_hour=max(1,math.ceil(time.total_seconds()/3600))
        cost=spot.cost * time_in_hour
    return render_template('admin_view_spot_details.html',spot=spot,cost=cost,lot=lot,user=user)

@app.route('/admin/delete_spot/<int:spot_id>', methods=['POST', 'GET'])
def delete_spot(spot_id):
    spot = Parking_spot.query.get_or_404(spot_id)
    if spot.status == 'A':  
        db.session.delete(spot)
        db.session.commit()
        print(f"Spot {spot_id} deleted successfully")
    else:
        print(f"Cannot delete spot {spot_id}: it is occupied")
    
    return redirect(url_for('view_spots', lot_id=spot.lot_id))

@app.route('/admin/edit_lot/<int:lot_id>', methods=['POST', 'GET'])
def edit_lot(lot_id):
    lot = Parking_lot.query.get_or_404(lot_id)
    if request.method=='POST':
        lot.prime_location=request.form['prime_location']
        lot.price=request.form['price']
        lot.address=request.form['address']
        lot.pincode=request.form['pincode']
        lot.max_spots=request.form['max_spots']
        db.session.commit()
        new_total_spots=lot.max_spots

        existing_spots=Parking_spot.query.filter_by(lot_id=lot.id).all()
        occupied_spots=[spot for spot in existing_spots if spot.status !='A']
        available_spots = [spot for spot in existing_spots if spot.status == 'A']
        
        total_current=len(existing_spots)
        total_occupied=len(occupied_spots)
        total_needed=int(new_total_spots)

        if total_needed > total_current:
            spot_to_add = total_needed-total_current
            for i in range(spot_to_add):
                new_spot= Parking_spot(lot_id=lot.id,status='A')
                db.session.add(new_spot)
            print(f"Added {spot_to_add} new spots")
        
        elif total_needed < total_current:
            end_spots=total_current-total_needed
            spots_to_remove=available_spots[:end_spots]
            if total_occupied <= (total_current-len(spots_to_remove)):
                for spot in spots_to_remove:
                    db.session.delete(spot)
                print(f"Removed {len(spots_to_remove)} available spots")
            else:
                lot.max_spots=total_current
                db.session.commit()

        db.session.commit()
        
        print(f"Lot {lot_id} updated successfully")
        return redirect(url_for('admin_home_navigate'))
    else:
        return render_template('admin_edit_lot.html',lot=lot)
    
@app.route('/admin/<page>')
def admin_page(page):
    if 'username' in session and session['username']=='admin':
         
        if page=='user_tab'and 'username' in session:
            username = session['username']
            users=User.query.filter(User.is_he_admin==False).all()
            return render_template('admin_user_tab.html',username=username,users=users)
        try:
            username = session['username']
            return render_template(f'admin_{page}.html',username=username)
        except:
            return "Page not found", 404
    else: 
        return redirect('/')
    
    
@app.route('/admin/delete_lot/<int:lot_id>')
def delete_lot(lot_id):
    lot = Parking_lot.query.get_or_404(lot_id)

    occupied = any(spot.status == 'O' for spot in lot.spots)
    if occupied:
        print(f"Cannot delete lot '{lot.prime_location}': some spots are occupied.")
        #return redirect(url_for('admin_home_navigate'),error="Spot occupied")
        flash("Spot occupied , cannot delete lot")
        return redirect(url_for('admin_home_navigate'))
    else:
        # First delete reservations linked to the spots in the lot
        for spot in lot.spots:
            Reservation.query.filter_by(spot_id=spot.id).delete()

        # Now delete the lot (which will also delete its spots because of cascade)
        db.session.delete(lot)
        db.session.commit()
        print(f"Lot '{lot.prime_location}' and related reservations deleted successfully.")

    return redirect(url_for('admin_home_navigate'))


@app.route('/edit_profile',methods=['GET','POST'])
def edit_profile():
    if 'username' not in session:
        return redirect('/')
    admin=User.query.filter_by(is_he_admin=True).first()
    user=User.query.filter_by(username=session['username']).first()
    if request.method=='POST':
         user.fullname = request.form['fullname']
         user.user_address = request.form['user_address']
         user.pincode = request.form['pincode']
       
         password = request.form.get('password')
         if password:
            user.password = password

         db.session.commit()
         if session['username']==admin.username:
            return redirect(url_for('admin_home_navigate'))
         else: 
            return redirect(url_for('user_home'))
      
    return render_template('edit_profile.html', user=user)

@app.route('/logout')
def logout():
    session.clear()      
    return redirect(url_for('login'))


@app.route('/user/home', methods=['GET'])
def user_home():
    if 'username' not in session:
        return redirect(url_for('login'))

    username = session['username']
    user = User.query.filter_by(username=username).first()
    name=user.fullname

    # recent parking history 
    #recent_reservations = Reservation.query.filter_by(user_id=user.id).order_by(Reservation.parking_time.desc()).all()
    all_reservations = Reservation.query.filter_by(user_id=user.id).order_by(Reservation.parking_time.desc()).all()

    recent_reservations = []
    for r in all_reservations:
        if r.spot and r.spot.lot:
            recent_reservations.append(r)


    # searching  parking lots
    search_word = request.args.get('search_word', '').strip()
    lots = []
    if search_word:
        lots = Parking_lot.query.filter(
            (Parking_lot.pincode.ilike(f"%{search_word}%")) |
            (Parking_lot.prime_location.ilike(f"%{search_word}%")) | 
            (Parking_lot.address.ilike(f"%{search_word}%"))
        ).all()

    return render_template('user_home.html',
                           username=name,
                           recent_reservations=recent_reservations,
                           lots=lots,
                           search_word=search_word)

  

@app.route('/user/book_lot/<int:lot_id>', methods=['GET', 'POST'])
def book_lot(lot_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    
    
    user = User.query.filter_by(username=session['username']).first()
    lot = Parking_lot.query.get_or_404(lot_id)

    # finding available spot
    spot = Parking_spot.query.filter_by(lot_id=lot.id, status='A').first()
    if not spot:
        
        return redirect(url_for('user_home'))

    if request.method == 'POST':
        vehicle_number = request.form['vehicle_number']
        
        reservation = Reservation(
            spot_id=spot.id,
            user_id=user.id,
            parking_time=datetime.now(),
            cost=lot.price,
            vehicle= vehicle_number
        )
        spot.status = 'O'  
        db.session.add(reservation)
        db.session.commit()
        
        return redirect(url_for('user_home'))

    return render_template('user_book_lot.html', 
                           spot_id=spot.id, 
                           lot_id=lot.id, 
                           user_id=user.id)




@app.route('/user/release/<int:reservation_id>')

def release(reservation_id):
    if 'username' not in session:
        return redirect(url_for('login'))
    reservation=Reservation.query.filter_by(id=reservation_id).first()
    release_time=datetime.now()
    time=release_time - reservation.parking_time 
    time_in_hour=max(1,math.ceil(time.total_seconds()/3600))
    cost=reservation.cost * time_in_hour
    
    return render_template('user_release_spot.html',reservation=reservation,release_time=release_time,cost=cost )
    

@app.route('/user/release_reservation/<int:reservation_id>')    
def release_reservation(reservation_id):
        
    reservation = Reservation.query.get_or_404(reservation_id)
    # Check if spot is already released
    if reservation.leaving_time:
        return redirect(url_for('user_home'))
    else:
        reservation.leaving_time = datetime.now()
        # Making the Parking Spot available
        spot = Parking_spot.query.get(reservation.spot_id)
        spot.status = 'A'

        #updating cost
        release_time=datetime.now()
        time=release_time - reservation.parking_time 
        time_in_hour=max(1,math.ceil(time.total_seconds()/3600))
        cost=reservation.cost * time_in_hour
        reservation.total_cost=cost 
        db.session.commit()
        

    return redirect(url_for('user_home'))



@app.route('/admin/summary')
def admin_summary():
    # all lots
    lots = Parking_lot.query.all()
    if 'username' not in session:
        return redirect(url_for('login'))
    else:
        username=session['username']
    # calculatingg revenue from each parking lot
    revenue = []
    for lot in lots:
        lot_revenue = sum(res.total_cost or 0 for spot in lot.spots for res in Reservation.query.filter_by(spot_id=spot.id).all())
        revenue.append({
            'lot_id': lot.id,
            'prime_location': lot.prime_location,
            'revenue': lot_revenue
        })

    #  Available and occupied spots
    available = 0
    occupied = 0
    for lot in lots:
        for spot in lot.spots:
            if spot.status == 'A':
                available = available + 1
            elif spot.status == 'O':
                occupied = occupied + 1

    
    return render_template('admin_summary_tab.html',
                           revenue_data=revenue,
                           available=available,
                           occupied=occupied,username=username)



@app.route('/user/summary')

def user_summary():
    if 'username' in session:
        username = session['username']
    user=User.query.filter_by(username=username).first()
    name=user.fullname
  
    reservations = Reservation.query.filter_by(user_id=user.id).all()

    # Counting reservations
    
    active = 0
    completed = 0

    for i in reservations:
        if i.leaving_time is None:
            active += 1
        elif i.leaving_time != None and i.spot_id != None:
            completed += 1


    
    # Calculatingg spending per lot
    lot_spending = {}
    for r in reservations:
        if r.spot and r.spot.lot:
            lot_name = r.spot.lot.prime_location
            lot_spending[lot_name] = lot_spending.get(lot_name, 0) + (r.total_cost or 0)

    lots = list(lot_spending.keys())
    amounts = list(lot_spending.values())

    return render_template('user_summary.html',
                           active=active,
                           completed=completed,
                           lots=lots,
                           amounts=amounts,
                           username=name)


@app.route('/admin/search', methods=['GET'])
def admin_search():
    search_for = request.args.get('search_for')   # user or lot
    search_by = request.args.get('search_by')     
    search_term = request.args.get('search_term') # like spot id ,username
    if 'username' in session:
        username = session['username']
        
        
    user_results = []
    lot_results = []
    spot_result=[]

    if search_for == 'user' and search_by and search_term:
        if search_by == 'user_id' and search_term.isdigit():
            user_results = User.query.filter(User.id == int(search_term), User.is_he_admin == False).all()
        elif search_by == 'username':
            user_results = User.query.filter(User.username.ilike(f"%{search_term}%"), User.is_he_admin == False).all()
        elif search_by == 'fullname':
            user_results = User.query.filter(User.fullname.ilike(f"%{search_term}%"), User.is_he_admin == False).all()
        elif search_by == 'pincode':
            user_results = User.query.filter(User.pincode.ilike(f"%{search_term}%"), User.is_he_admin == False).all()
    
    elif search_for == 'lot' and search_by and search_term:
        if search_by == 'lot_id' and search_term.isdigit():
            lot_results = Parking_lot.query.filter(Parking_lot.id == int(search_term)).all()
        elif search_by == 'prime_location':
            lot_results = Parking_lot.query.filter(Parking_lot.prime_location.ilike(f"%{search_term}%")).all()
        elif search_by == 'pincode':
            lot_results = Parking_lot.query.filter(Parking_lot.pincode.ilike(f"%{search_term}%")).all()
    
    elif search_for == 'spot' and search_by and search_term:
        if search_by == 'spot_id' and search_term.isdigit():
            spot_result= Parking_spot.query.filter(Parking_spot.id == int(search_term)).all()
        else:
            pass

    return render_template('admin_search_tab.html',username=username,user_results=user_results,lot_results=lot_results,spot_result=spot_result,search_for=search_for, search_by=search_by,search_term=search_term)





if __name__ == "__main__":
    db.create_all() #db creating 
    admin_data() #adding admin to  db
    app.run(debug=True)
