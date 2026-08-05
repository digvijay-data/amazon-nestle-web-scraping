# 🛒 Amazon Nestlé Products Web Scraping & Data Analysis

## 📌 Project Overview

This project is an end-to-end **Web Scraping and Data Analysis** application built using Python. It scrapes Nestlé food product information from Amazon India, cleans the collected data, performs Exploratory Data Analysis (EDA), and presents insights through visualizations and an interactive Streamlit dashboard.

The project demonstrates the complete data pipeline from data collection to visualization and serves as a strong portfolio project for aspiring Data Analysts and Data Scientists.

---

## 🚀 Features

- Scrapes Nestlé product data from Amazon India
- Extracts Product Name, Price, and Rating
- Cleans and preprocesses scraped data
- Stores data in CSV format
- Performs Exploratory Data Analysis (EDA)
- Displays summary statistics
- Generates informative visualizations
- Interactive dashboard built with Streamlit

---

## 🛠️ Technologies Used

- Python
- BeautifulSoup
- Requests
- Pandas
- Matplotlib
- Streamlit

---

## 📂 Project Structure

```text
web-scrapping/
│
├── app.py
├── scraper.py
├── eda.py
├── amazon_nestle_products.csv
├── requirements.txt
├── README.md
├── .gitignore
└── images/
    ├── dashboard.png
    ├── price_distribution.png
    └── rating_distribution.png
```

---

## 📊 Data Collected

The scraper collects the following information:

- Product Name
- Product Price
- Product Rating

---

## 📈 Exploratory Data Analysis

The project includes:

- Dataset Preview
- Dataset Information
- Basic Statistics
- Average Price
- Average Rating
- Highest & Lowest Price
- Highest & Lowest Rating
- Top 10 Most Expensive Products
- Top 10 Highest Rated Products

---

## 📷 Project Visualizations

### Dashboard

![Dashboard](images/dashboard.png)

### Price Distribution

![Price Distribution](images/price_distribution.png)

### Rating Distribution

![Rating Distribution](images/rating_distribution.png)

---

## ▶️ Installation

Clone the repository

```bash
git clone https://github.com/yourusername/amazon-nestle-web-scraping.git
```

Navigate to the project folder

```bash
cd amazon-nestle-web-scraping
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Usage

### Run the Web Scraper

```bash
python scraper.py
```

### Perform Data Analysis

```bash
python eda.py
```

### Launch the Streamlit Dashboard

```bash
streamlit run app.py
```

---

## 📌 Output

The scraper generates a cleaned dataset:

```
amazon_nestle_products.csv
```

The EDA module generates:

- Price Distribution
- Rating Distribution
- Statistical Summary

The Streamlit dashboard provides an interactive overview of the scraped data.

---

## 🔮 Future Improvements

- Scrape product reviews
- Export data to Excel
- Deploy Streamlit dashboard online
- Add advanced search and filtering
- Perform sentiment analysis on customer reviews
- Schedule automatic daily scraping

---

## 🤝 Contributing

Contributions are welcome! Feel free to fork this repository and submit a pull request.

---

## 📜 License

This project is intended for educational and portfolio purposes.

---

# 👨‍💻 Author

**Digvijay Chauhan**

**LinkedIn: [Connect with me](https://www.linkedin.com/in/your-linkedin-id)**
**Portfolio / GitHub: [@digvijay-data](https://github.com/digvijay-data)**