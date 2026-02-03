import os
import pandas as pd
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from datetime import datetime

TOKEN = os.getenv("8466935212:AAF0MW2_DJdxs7Wk7_tTOdJMOw1RF0yFabI")
FILE = "roster.xlsx"


def get_staff():
    df = pd.read_excel(FILE, sheet_name="Staff")
    return df[df["Active"]=="Yes"]["Name"].tolist()


def save(df, sheet):
    with pd.ExcelWriter(FILE, mode="a", if_sheet_exists="replace") as writer:
        df.to_excel(writer, sheet_name=sheet, index=False)


def makeroster_file():
    staff = get_staff()
    shifts = ["11AM-11PM","3PM-3AM","5:30PM-5:30AM","OFF"]
    days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

    data=[]
    for i,d in enumerate(days):
        rotated = staff[i:] + staff[:i]
        row=[d]
        for j in range(len(rotated)):
            row.append(shifts[j%4])
        data.append(row)

    df = pd.DataFrame(data, columns=["Day"]+staff)
    save(df,"Roster")


async def makeroster(update:Update,context:ContextTypes.DEFAULT_TYPE):
    makeroster_file()
    await update.message.reply_text("Roster created ✅")


async def week(update:Update,context:ContextTypes.DEFAULT_TYPE):
    df=pd.read_excel(FILE,sheet_name="Roster")
    await update.message.reply_text(df.to_string(index=False))


async def myshift(update:Update,context:ContextTypes.DEFAULT_TYPE):
    name=update.message.from_user.first_name
    today=datetime.today().strftime('%a')
    df=pd.read_excel(FILE,sheet_name="Roster")
    row=df[df["Day"]==today]
    await update.message.reply_text(f"Today: {row[name].values[0]}")


app=ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("makeroster",makeroster))
app.add_handler(CommandHandler("week",week))
app.add_handler(CommandHandler("myshift",myshift))

app.run_polling()
