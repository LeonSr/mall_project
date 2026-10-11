from mall import app,db
from mall.models import Floor,RentalUnit

with app.app_context():
    db.create_all()
   
    
if __name__ == "__main__":
    app.run(debug=True)