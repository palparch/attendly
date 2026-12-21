import pandas as pd
import os
from datetime import datetime

def mark_attendance(username):
	date = datetime.now().strftime("%Y-%m-%d")
	time = datetime.now().strftime("%H:%M:%S")
	month = datetime.now().strftime("%Y-%m")

	file = "attendance/" + month + ".csv"

	if os.path.exists(file):
		df = pd.read_csv(file)
	else:
		df = pd.DataFrame(columns=["username", "date", "time"])
		df.to_csv(file, index=False)

	if ((df["username"] == username) & (df["date"] == date)).any():
		print("Attendance already marked")
	else:
		new_row = pd.DataFrame([[username, date, time]],
							   columns=["username", "date", "time"])

		df = pd.concat([df, new_row], ignore_index=True)
		df.to_csv(file, index=False)

		print("Attendance marked")

