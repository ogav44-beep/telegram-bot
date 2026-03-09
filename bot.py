from docx import Document
import pandas as pd
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

TOKEN = "8712411778:AAHm-UGtg8urRKy_sXbCfbtr1oqd__ZHvVU"

def convert_units(unit, value):

    if unit == "100 м":
        return "м", value * 100
    if unit == "100 м2":
        return "м²", value * 100
    if unit == "1000 м2":
        return "м²", value * 1000
    if unit == "100 м3":
        return "м³", value * 100
    if unit == "1000 м3":
        return "м³", value * 1000
    if unit == "100 шт":
        return "шт", value * 100

    return unit, value


def parse_docx(file):

    doc = Document(file)

    works = []

    valid_units = ["100 м", "100 м2", "1000 м2", "100 м3", "1000 м3", "т", "шт", "100 шт"]

    for table in doc.tables:

        for row in table.rows[1:]:

            cells = row.cells

            try:

                name = cells[1].text.strip()
                unit = cells[2].text.strip()
                volume = cells[3].text.strip().replace(",", ".")

                if unit not in valid_units:
                    continue

                volume = float(volume)

                unit, volume = convert_units(unit, volume)

                works.append((name, unit, volume))

            except:
                pass

    df = pd.DataFrame(works, columns=["work","unit","value"])

    df = df.groupby(["work","unit"]).sum().reset_index()

    return df

    df = pd.DataFrame(works, columns=["work", "unit", "value"])

    df = df.groupby(["work","unit"]).sum().reset_index()

    return df


async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):

    file = await update.message.document.get_file()

    path = "input.docx"

    await file.download_to_drive(path)

    df = parse_docx(path)

    text = ""

    for _, row in df.iterrows():

        text += f"{row['work']} — {round(row['value'],2)} {row['unit']}\n"

    await update.message.reply_text(text)


app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(MessageHandler(filters.Document.ALL, handle_file))

print("Бот запущен...")

app.run_polling()