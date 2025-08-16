from fastapi import FastAPI, File, UploadFile, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pathlib import Path
import shutil
import uuid
from typing import Optional


from db_utils import create_database, insert_slip

# Import your extraction and logging functions (real ones or stubs)
from extract_and_log_slip import extract_slip_data, save_to_customer_log

# Make sure DB and tables exist at startup
create_database()

app = FastAPI()

from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")


templates = Jinja2Templates(directory="templates")
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

@app.post("/extract")
async def extract_endpoint(request: Request, file: UploadFile = File(...)):
    filename = f"{uuid.uuid4()}_{file.filename}"
    file_path = UPLOAD_DIR / filename
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    data = extract_slip_data(file_path) or {}
    data['uploaded_image'] = filename
    return templates.TemplateResponse("review.html", {"request": request, "data": data})

@app.post("/process", response_class=HTMLResponse)
async def process_data(
    request: Request,
    miller_name: str = Form(""),
    Name: str = Form(...),
    RST_No: str = Form(...),
    Bags: int = Form(...),
    Tons: str = Form(...),
    Net_Wt_Kg: float = Form(...),
    Date_Gross: str = Form(""),
    Vehicle_No: str = Form(""),
    farmer_price: int = Form(...),
    moisture_cutting: Optional[int] = Form(None),  # <---- This line changed
    mill_price: int = Form(...),
    type_of_grains: str = Form(""),
    moisture: str = Form(""),
    phone_number: str = Form(""),
    aadhaar: str = Form(""),
    note: str = Form("")
):
    # CALCULATIONS
    source = Bags
    net_weight = Net_Wt_Kg 
    final_weight = net_weight - source
    bags_75 = round(final_weight / 75, 3)
    mill_amount = round(bags_75 * mill_price, 2)


    if not moisture_cutting or int(moisture_cutting) == 0:
        Mc_cutting = 0
        final_mc_amount_farmer = 0
        final_mc_amount_miller = 0
    else:
        Mc_cutting = int(moisture_cutting) * bags_75
        final_mc_amount_farmer = farmer_amount - Mc_cutting
        final_mc_amount_miller = mill_amount - Mc_cutting
   
    farmer_amount = round(bags_75 * farmer_price, 2)
    commission = round(mill_amount - farmer_amount, 2)
    ikp_bags_equivalent = round(mill_amount / 920, 2)
    # STRUCTURE REPORT DICT
    final_report = {
        "Miller_Name": miller_name,
        "Name": Name,
        "RST_No": RST_No,
       # "Bags": Bags,
        "Net_Weight_Kg": net_weight,
        "Calculations": {
            "Final_Paddy_Weight": final_weight,
            "Bags_75kg": bags_75,
            "Mill_Amount": mill_amount,
            "Farmer_Amount": farmer_amount,
            #"IKP_Bags_Equivalent": ikp_bags_equivalent,
            "final_mc_amount_farmer": final_mc_amount_farmer,
            "final_mc_amount_miller": final_mc_amount_miller,
            "moisture_cutting": moisture_cutting,
        }
    }

    # DATABASE INSERT (if you want to store in sqlite)
    insert_slip({
        "miller_name": miller_name,
        "customer_name": Name,
        "rst_no": RST_No,
        "bags": Bags,
        "tons": Tons,
        "net_weight_kg": net_weight,
        "date_gross": Date_Gross,
        "vehicle_no": Vehicle_No,
        "moisture": moisture,
        "type_of_grains": type_of_grains,
        "aadhaar": aadhaar,
        "note": note,
        "miller_price": mill_price,
        "farmer_price": farmer_price,
        "phone_number": phone_number,
        "final_paddy_weight_kg": final_weight,
        "bags_75kg": bags_75,
        "mill_amount": mill_amount,
        "farmer_amount": farmer_amount,
        "commission": commission,
        "final_mc_amount_farmer": final_mc_amount_farmer,
        "final_mc_amount_miller": final_mc_amount_miller,
         "moisture_cutting": moisture_cutting,
        "ikp_bags_equivalent": ikp_bags_equivalent,
    })

    # Save to JSON log (optional)
    save_to_customer_log(final_report)

    # RETURN WITH FIXED KEY "data" TO MATCH YOUR TEMPLATE
    return templates.TemplateResponse("result.html", {"request": request, "data": final_report})

