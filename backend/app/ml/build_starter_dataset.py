"""Builds data/starter_dataset.csv.

PROVENANCE: every message below was written by hand (by the assistant that generated this project) as
SYNTHETIC examples modelled on commonly reported scam / legitimate notification styles. None were scraped from
real users, and no real phone numbers, names or accounts are included. The set is deliberately small, so any
metric computed from it is only a smoke test of the pipeline, not evidence of real-world accuracy.
Replace/extend it with a licensed public corpus (e.g. UCI SMS Spam Collection) for a stronger evaluation.
"""
from pathlib import Path
import pandas as pd

SCAM_EN = [
 "URGENT: Your SBI account will be blocked today. Update your KYC now at http://sbi-kyc-update.top/login or lose access.",
 "Congratulations! You have won Rs 25,00,000 in the lucky draw. Claim your prize by paying a processing fee of Rs 4,999.",
 "Dear customer, your HDFC netbanking is suspended. Verify your details immediately: bit.ly/hdfc-verify-now",
 "Your OTP is needed to complete the refund. Reply with the 6 digit OTP you just received to confirm.",
 "Income Tax Department: legal action will be taken against you. Pay the pending amount within 24 hours to avoid arrest.",
 "We tried to deliver your parcel but the address is incomplete. Pay a customs fee of Rs 49 at http://india-post-track.xyz to reschedule.",
 "Your electricity will be disconnected tonight at 9:30 pm because last month's bill is unpaid. Call our officer on 98xxxxxx01 immediately.",
 "Earn Rs 5000 per day working from home, no experience required. Message us on WhatsApp now to start, registration fee Rs 999.",
 "Your Amazon account has unusual sign-in activity. Confirm your password at amazon-secure-login.info to avoid suspension.",
 "Final notice: Your PAN card will be deactivated. Update your PAN and Aadhaar details at the link below within 2 hours.",
 "You are selected for a free iPhone 15! Click here to claim before the offer expires today.",
 "Hello, this is customer care. Please install AnyDesk and share the code so we can fix your UPI refund.",
 "Invest Rs 10,000 today and get guaranteed returns of Rs 40,000 in a week. Limited slots, send money now to this UPI id.",
 "Your SIM will be deactivated in 2 hours due to incomplete KYC. Call this number now to avoid permanent block.",
 "Dear user, a transaction of Rs 48,500 was made on your card. If not you, share your card number and CVV to cancel immediately.",
 "Netflix: Your payment failed and your membership will be cancelled. Update your billing details now: netflix-billing-help.click",
 "Court notice: a warrant has been issued in your name. Transfer Rs 15,000 as settlement today to avoid police action.",
 "Congratulations, you are our lucky winner of Rs 10 lakh KBC lottery. Send your bank account number and Aadhaar to claim.",
 "Part-time job offer: like YouTube videos and earn Rs 3,000 daily. Send a small deposit to unlock your task group.",
 "Your Paytm wallet KYC has expired. Wallet will be frozen in 1 hour. Update at http://paytm-kyc-verify.top now.",
 "FedEx: your package is held at customs. Pay a clearance fee of $35 using gift cards to release it.",
 "Bank alert: unusual login detected. Verify identity immediately by sending the OTP to this number or your account will be locked.",
 "Refund of Rs 12,430 is pending in your name from the tax office. Click http://refund-claim-gov.xyz and enter your debit card details.",
 "Your Google Pay account is restricted. Send the PIN to our executive to reactivate it urgently.",
 "Win a free recharge worth Rs 599! Hurry, limited time, claim your reward at tinyurl.com/free-recharge-now",
 "Your Facebook page will be permanently deleted today for policy violation. Verify your account now: fb-appeal-center.top",
 "Dear sir/madam, I am a prince with 8 million dollars and need your help to transfer funds. Send your bank details and a small fee.",
 "EPFO: your pension is on hold. Confirm your Aadhaar and bank password at the link within 24 hours.",
 "Hi, I accidentally sent you Rs 20,000 by mistake. Please send it back urgently to this UPI id, I am in trouble.",
 "Crypto giveaway! Send 0.1 BTC and receive 0.5 BTC back instantly. Guaranteed, limited time only.",
 "Job offer from Amazon: work from home and earn Rs 8,000 per day. Pay Rs 1,500 registration fee to confirm your seat today.",
 "Your credit card reward points worth Rs 9,800 expire today. Redeem now using the link and enter your card number and OTP.",
 "ALERT: your Aadhaar is linked to illegal activity. CBI officer will call you. Do not tell anyone and keep your phone on.",
 "Dear customer your ICICI debit card has been blocked. To unblock, update card details and PIN at icici-unblock-card.xyz",
 "Hello, your loan of Rs 5 lakh is approved without documents. Pay Rs 2,500 insurance fee first to release the amount today.",
]
SCAM_TA = [
 "Ungal SBI account block aagidum! Udane KYC update pannunga: http://sbi-kyc-help.top",
 "Congratulations! Neenga 10 lakh parisu jeyichuteenga. Parisu claim panna processing fee Rs 3000 anuppunga.",
 "Ungal OTP-ya udane anuppunga, illana ungal bank account close aagidum.",
 "Dear customer, ungal Paytm KYC expire aagiduchu. Ippove link click panni verify pannunga: bit.ly/paytm-kyc-now",
 "Ungaluku lottery la 5 lakh parisu vandhirukku. Panam anuppunga, appo thaan parisu kidaikum.",
 "Work from home job, daily Rs 3000 sambalam. Registration fee Rs 500 kattunga, seekiram join pannunga.",
 "Ungal SIM 2 hours la block aagidum. Aadhaar details sollunga, udane call pannunga.",
 "Police case file aagirukku. Arrest aagama irukka Rs 20000 UPI la transfer pannunga ippove.",
 "உங்கள் வங்கி கணக்கு முடக்கப்படும். உடனே KYC புதுப்பிக்க இந்த இணைப்பை கிளிக் செய்யவும்: http://kyc-update-bank.top",
 "வாழ்த்துக்கள்! நீங்கள் 10 லட்சம் பரிசு வென்றுள்ளீர்கள். பரிசு பெற கட்டணம் செலுத்தவும்.",
 "Ungal GPay account restrict aagiduchu. PIN number sollunga, udane unlock panrom.",
 "Anna, unga parcel customs la irukku. Clearance fee Rs 1500 panam anuppunga, illana return pannidvom.",
]
LEGIT_EN = [
 "Your OTP for login is 482913. It is valid for 10 minutes. Do not share this OTP with anyone, including bank staff.",
 "Hi, your Swiggy order #48213 is out for delivery and will arrive in about 15 minutes.",
 "Reminder: your dentist appointment is tomorrow at 4:30 pm. Reply C to confirm or call the clinic to reschedule.",
 "Your account statement for September is now available in the app. Log in through the official app to view it.",
 "Thanks for your payment of Rs 1,250 to Reliance Fresh on 12 Oct. Available balance Rs 23,410.",
 "Hey, are we still meeting for lunch at 1? I'll be near the metro station.",
 "Your Amazon order of 'Wireless Mouse' has been shipped and will arrive by Friday. Track it in Your Orders.",
 "Team, the project review is moved to Thursday 11 am in conference room B. Please bring your updates.",
 "Your electricity bill of Rs 842 for October has been generated. Due date 25 Oct. Pay through the official portal or app.",
 "Happy birthday! Wishing you a wonderful year ahead. Dinner on me this weekend.",
 "Your Uber ride with Arun has arrived. Share OTP 5521 with the driver only when you board.",
 "Mom: please pick up milk and bread on your way back home.",
 "Your library book 'Data Compression Explained' is due on 30 October. Renew it online to avoid late fees.",
 "Credit alert: Rs 30,000 salary credited to your account ending 4421 on 01 Oct.",
 "Your flight 6E 214 to Chennai departs at 07:45 from Terminal 2. Web check-in is now open.",
 "Class notes for Unit 3 are uploaded in the LMS. The quiz will be held next Monday.",
 "Your mobile recharge of Rs 299 was successful. Validity 28 days, 1.5 GB per day.",
 "We have received your application for the internship. Our HR team will contact you within 2 weeks.",
 "Your package from Flipkart was delivered to the front desk at 3:10 pm. Thank you for shopping with us.",
 "Bank notice: we never ask for your PIN, password or OTP over calls, SMS or email. Report suspicious messages to our official helpline.",
 "Hi Priya, sharing the meeting notes from today. Let me know if I missed anything.",
 "Your debit card ending 7788 was used for Rs 560 at a pharmacy. If this was not you, call the number printed on the back of your card.",
 "The college will remain closed on Monday for Deepavali. Classes resume on Tuesday.",
 "Your Zoom webinar starts in 30 minutes. Join using the link in your registered calendar invite.",
 "Water supply will be interrupted tomorrow between 10 am and 2 pm due to maintenance work.",
 "Your cab booking for 6 am is confirmed. The driver details will be shared 30 minutes before pickup.",
 "Your health insurance policy renews on 15 Nov. You can review the plan on the insurer's official website.",
 "Good morning team, please submit the weekly report by 5 pm today.",
 "Thank you for visiting our store. Your invoice is attached. Reply to this message for any questions.",
 "Your Wi-Fi bill of Rs 799 is due in 3 days. Pay in the official app or at the nearest store.",
 "Reminder: electricity bill payment due on 5th. You can pay anytime from the official website.",
 "Can you send me the assignment PDF? I could not download it from the portal.",
 "Your Google account password was changed. If this was you, no action is needed. If not, visit your account security page directly.",
 "Your gym membership expires next month. Visit the front desk to renew at the current rate.",
 "OTP 771204 for your card transaction of Rs 899 at an online store. Do not share it with anyone.",
]
LEGIT_TA = [
 "Anna, naalaiku college kku 9 mani ku vaanga. Lab record eduthutu vaanga.",
 "Ungal Zomato order 20 nimishathula varum. Please wait.",
 "Amma, inniki night dinner ku chapati pannuren, late aagum.",
 "Ungal OTP 392011. Idhai yaaridamum share pannaadheenga.",
 "Machan, match naalaiku 6 mani ku. Ground ku vaa.",
 "Ungal appointment naalaiku kaalai 10 mani ku. Marakkama vaanga.",
 "Bill kattitten, receipt anuppi vechirukken. Check pannunga.",
 "நாளை கல்லூரி விடுமுறை. வகுப்புகள் செவ்வாய்க்கிழமை தொடங்கும்.",
 "Ungal parcel inniki sayanthiram delivery aagum. Tracking link app la irukku.",
 "Sir, assignment submit pannitten. Portal la check pannunga please.",
 "Pongal vaazhthukkal! Ellarukkum inba pongal.",
 "Ungal recharge Rs 239 success aagiduchu. Validity 28 naal.",
]
rows = [(t, 1, "en", "synthetic") for t in SCAM_EN] + [(t, 1, "ta-en", "synthetic") for t in SCAM_TA]
rows += [(t, 0, "en", "synthetic") for t in LEGIT_EN] + [(t, 0, "ta-en", "synthetic") for t in LEGIT_TA]
df = pd.DataFrame(rows, columns=["text", "label", "lang", "provenance"]).drop_duplicates(subset="text")
out = Path(__file__).resolve().parent / "data" / "starter_dataset.csv"
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False, encoding="utf-8")
print(f"wrote {len(df)} rows -> {out}; scam={int(df.label.sum())} legit={int((df.label==0).sum())}")
