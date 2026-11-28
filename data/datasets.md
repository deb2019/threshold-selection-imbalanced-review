# Datasets

The class encoded 1 is the positive class throughout. IR is the majority count divided by the minority count. Counts are those of the files actually used in the experiments (taken from the experiment audit records). Datasets are not redistributed in this repository; download them from the sources below and respect their licences. Machine-readable versions: `datasets_R1_R2.csv`, `datasets_B1.csv` and `Supplementary_Datasets.xlsx`.

## R0 / R1 / R2: focused real-data tasks

| Task | Dataset | Positive event | Split policy | N | Positives | IR |
|---|---|---|---|---|---|---|
| Blood | [Blood Transfusion Service Center](https://archive.ics.uci.edu/dataset/176/blood+transfusion+service+center) | Donation = 1 | Stratified 60/20/20 | 748 | 178 | 3.2 |
| Cervical | [Cervical Cancer (Risk Factors)](https://archive.ics.uci.edu/dataset/383/cervical+cancer+risk+factors) | Biopsy = 1 | Stratified 60/20/20 | 858 | 55 | 14.6 |
| Infrared | [Infrared Thermography Temperature](https://archive.ics.uci.edu/dataset/925/infrared+thermography+temperature+dataset) | aveOralF >= 38 | Stratified 60/20/20 | 1020 | 32 | 30.88 |
| Credit | [Credit Card Fraud Detection (ULB)](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) | Class = 1 | Chronological 60/20/20 | 284807 | 492 | 577.88 |
| Ozone | [Ozone Level Detection](https://archive.ics.uci.edu/dataset/172/ozone+level+detection) | Ozone day = 1 | Chronological 60/20/20 | 2534 | 160 | 14.84 |
| Shill | [Shill Bidding Dataset](https://archive.ics.uci.edu/dataset/562/shill+bidding+dataset) | Class = 1 | Auction-group split | 6321 | 675 | 8.36 |
| APS | [APS Failure at Scania Trucks](https://archive.ics.uci.edu/dataset/421/aps+failure+at+scania+trucks) | pos = 1 | Original test; 75/25 fit/selection | 76000 | 1375 | 54.27 |
| CARAVAN | [Insurance Company Benchmark (COIL 2000)](https://archive.ics.uci.edu/dataset/125/insurance+company+benchmark+coil+2000) | CARAVAN = 1 | Original test; 75/25 fit/selection | 9822 | 586 | 15.76 |
| Shoppers | [Online Shoppers Purchasing Intention](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset) | Revenue = True | Stratified 60/20/20 | 12330 | 1908 | 5.46 |
| Intrusion | [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html) | Non-BENIGN flow | Stratified 60/20/20 | 170366 | 2180 | 77.15 |
| Airline | [source to confirm] (source not recorded) | recommended = yes | Stratified 60/20/20 | 1324 | 572 | 1.31 |
| BETH | [BETH cybersecurity dataset](https://www.kaggle.com/datasets/katehighnam/beth-dataset) | sus = 1 | Original train/val/test | 1141078 | 173514 | 5.58 |

APS and Shoppers are also used in R2. BETH is analysed as a separate distribution-shift case.

## B1: broad benchmark (59 tasks)

| ID | Dataset | Category | Target (positive = 1) | N | Positives | Predictors used | IR | Note |
|---|---|---|---|---|---|---|---|---|
| d001 | [Android Malware Detection](https://www.kaggle.com/datasets/subhajournal/android-malware-detection) | Cybersecurity | Label | 28620 | 4912 | 80 | 4.83 |  |
| d002 | [Classification of Malwares (CLaMP)](https://www.kaggle.com/datasets/saurabhshahane/classification-of-malwares) | Cybersecurity | class | 3032 | 544 | 69 | 4.57 |  |
| d003 | [Dataset for Link Phishing Detection](https://www.kaggle.com/datasets/winson13/dataset-for-link-phishing-detection/data) | Cybersecurity | status | 10861 | 1145 | 84 | 8.49 |  |
| d004 | [Healthcare Ransomware Dataset](https://www.kaggle.com/datasets/rivalytics/healthcare-ransomware-dataset/data) | Cybersecurity | data_stolen | 5000 | 1148 | 13 | 3.36 |  |
| d005 | [Malware Detection Dataset](https://www.kaggle.com/datasets/ankit1743/android-malware-detection-dataset) | Cybersecurity | Result | 5392 | 525 | 86 | 9.27 |  |
| d006 | [CIC-IDS2017 (web-attack subset)](https://www.unb.ca/cic/datasets/ids-2017.html) | Cybersecurity | Label | 29957 | 418 | 78 | 70.67 |  |
| d007 | [Tabular dataset ready for malicious url detection](https://www.kaggle.com/datasets/pilarpieiro/tabular-dataset-ready-for-malicious-url-detection/data) | Cybersecurity | label | 4206 | 895 | 56 | 3.7 |  |
| d008 | [PhiUSIIL Phishing URL](https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset) | Cybersecurity | label | 40000 | 4000 | 50 | 9.0 |  |
| d009 | [RT-IoT2022](https://archive.ics.uci.edu/dataset/942/rt-iot2022) | Cybersecurity | target | 5037 | 37 | 79 | 135.14 |  |
| d010 | CC App (source not recorded) | Finance and marketing | Label | 1047 | 103 | 11 | 9.17 |  |
| d011 | [Credit Card Spending Habits in India](https://www.kaggle.com/datasets/thedevastator/analyzing-credit-card-spending-habits-in-india/code) | Finance and marketing | Target | 26052 | 2606 | 13 | 9.0 |  |
| d012 | [Credit Cars approval](https://www.kaggle.com/datasets/prena0808/statlog-german-credit-data) | Finance and marketing | Category | 820 | 120 | 48 | 5.83 |  |
| d013 | [Credit card approval 2](https://github.com/semasuka/Credit-card-approval-prediction-classification/blob/main/dataset/train.csv) | Finance and marketing | Target | 36457 | 616 | 47 | 58.18 |  |
| d014 | [Credit_c_appr](https://github.com/tahsinjahinkhalid/Credit_Card_Approval_Classification/blob/main/data/cc_approval_cleaned.csv) | Finance and marketing | ApprovalStatus | 422 | 115 | 13 | 2.67 |  |
| d015 | [Insurance Claim Prediction](https://www.kaggle.com/code/yasserh/insurance-claim-prediction-top-ml-models/input) | Finance and marketing | insuranceclaim | 883 | 100 | 7 | 7.83 |  |
| d016 | [Insurance Claimed](https://data.mendeley.com/datasets/992mh7dk9y/2) | Finance and marketing | fraud_reported | 1000 | 247 | 33 | 3.05 |  |
| d017 | [insurance+company+benchmark+coil+2000](https://archive.ics.uci.edu/dataset/125/insurance+company+benchmark+coil+2000) | Finance and marketing | CARAVAN | 9822 | 586 | 85 | 15.76 |  |
| d018 | [Loan Dataset](https://www.geeksforgeeks.org/loan-approval-prediction-using-machine-learning/) | Finance and marketing | Loan_Status | 598 | 411 | 11 | 2.2 | Positive-majority task; included in all 59 tasks, excluded from the 57-task minority-positive summary. |
| d019 | [Loan Default Prediction](https://www.kaggle.com/datasets/kmldas/loan-default-prediction) | Finance and marketing | good_bad_flag | 4376 | 953 | 12 | 3.59 |  |
| d020 | [Loan-Approval Dataset](https://www.kaggle.com/datasets/architsharma01/loan-approval-prediction-dataset) | Finance and marketing | loan_status | 4269 | 1613 | 11 | 1.65 |  |
| d021 | [Loan-Approval-Prediction](https://github.com/prasertcbs/basic-dataset/blob/master/Loan-Approval-Prediction.csv) | Finance and marketing | Loan_Status | 614 | 192 | 11 | 2.2 |  |
| d022 | [CUSTOMER CHURN PREDICTION](https://www.kaggle.com/code/bhartiprasad17/customer-churn-prediction/input) | Finance and marketing | Churn | 7032 | 1869 | 30 | 2.76 |  |
| d023 | [Customer_Churn_Analysisdata](https://github.com/rohit-chandra/Customer_Churn_Analysis/blob/main/data/Customer_churn_raw.csv) | Finance and marketing | Churn | 3150 | 495 | 66 | 5.36 |  |
| d024 | [bank+marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing) | Finance and marketing | success | 41188 | 1373 | 46 | 29.0 |  |
| d025 | [iranian+churn+dataset](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) | Finance and marketing | Churn | 3150 | 495 | 13 | 5.36 |  |
| d026 | [online+shoppers+purchasing+intention+dataset](https://archive.ics.uci.edu/dataset/468/online+shoppers+purchasing+intention+dataset.) | Finance and marketing | Revenue | 12330 | 1908 | 17 | 5.46 |  |
| d027 | [Airbnb for Boston with fraud detection](https://www.kaggle.com/datasets/hawkingcr/airbnb-for-boston-with-fraud-detection) | Fraud detection | fraud | 3585 | 767 | 20 | 3.67 |  |
| d028 | [Bank Transaction Dataset for Fraud Detection](https://www.kaggle.com/datasets/valakhorasani/bank-transaction-dataset-for-fraud-detection) | Fraud detection | IsFraud | 2512 | 126 | 53 | 18.94 |  |
| d029 | [Credit Card Fraud](https://www.kaggle.com/datasets/kartik2112/fraud-detection) | Fraud detection | is_fraud | 10359 | 48 | 1187 | 214.81 |  |
| d030 | [Credit Card Fraud Detection](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud/data) | Fraud detection | Class | 284807 | 492 | 29 | 577.88 | chronological split |
| d031 | [Fraudulent Claim on Cars Physical Damage](https://www.kaggle.com/datasets/surekharamireddy/fraudulent-claim-on-cars-physical-damage) | Fraud detection | fraud | 17998 | 2816 | 22 | 5.39 |  |
| d032 | [Healthcare Providers Data For Anomaly Detection](https://www.kaggle.com/datasets/tamilsel/healthcare-providers-data) | Fraud detection | PotentialFraud | 100000 | 118 | 20 | 846.46 |  |
| d033 | [Insurance Fraud Detection](https://www.kaggle.com/datasets/arpan129/insurance-fraud-detection) | Fraud detection | police_report_available_YES | 1000 | 314 | 91 | 2.18 | target is police-report availability, not fraud |
| d034 | [Learning from Imbalanced Insurance Data](https://www.kaggle.com/datasets/arashnic/imbalanced-data-practice) | Fraud detection | Response | 20632 | 3323 | 10 | 5.21 |  |
| d035 | [Loan Application & Transaction Fraud Detection](https://www.kaggle.com/datasets/prajwaldongre/loan-application-and-transaction-fraud-detection) | Fraud detection | Fraudulent | 50000 | 484 | 28 | 102.31 |  |
| d036 | [Alzheimers](https://www.kaggle.com/datasets/rabieelkharoua/alzheimers-disease-dataset) | Medical | Diagnosis | 2149 | 760 | 32 | 1.83 |  |
| d037 | [Breast Cancer Prediction](https://www.kaggle.com/datasets/marshalpatel3558/breast-cancer-prediction) | Medical | Status | 4024 | 616 | 14 | 5.53 |  |
| d038 | [CDC Diabetes Health Indicators](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) | Medical | Diabetes_binary | 229474 | 35097 | 21 | 5.54 |  |
| d039 | [Healthy Lifestyle](https://www.kaggle.com/datasets/aditibabu/healthy-lifestyle) | Medical | Label | 11544 | 1924 | 45 | 5.0 |  |
| d040 | [Hospital Length of Stay Dataset Microsoft](https://www.kaggle.com/datasets/aayushchou/hospital-length-of-stay-dataset-microsoft) | Medical | long_stay | 100000 | 8565 | 24 | 10.68 |  |
| d041 | [ICU Patient Outcome Prediction](https://www.kaggle.com/datasets/fdemoribajolin/death-classification-icu) | Medical | target | 3600 | 503 | 119 | 6.16 |  |
| d042 | [NHS Admissions Data 2011 2020](https://www.kaggle.com/datasets/tomfarnell/nhs-admissions-data-2011-2020) | Medical | Target_High_Admission | 8043 | 1341 | 9 | 5.0 |  |
| d043 | [Ovarian Cancer](https://www.kaggle.com/datasets/datasetengineer/ovarian-cancer-risk-and-progression-data) | Medical | RiskLabel_Binary | 16000 | 3201 | 31 | 4.0 |  |
| d044 | [Ovarian Cancer Risk and Progression Data](https://www.kaggle.com/datasets/datasetengineer/ovarian-cancer-risk-and-progression-data) | Medical | RiskLabel | 45000 | 5000 | 31 | 8.0 |  |
| d045 | [Parkinson Disease (PD) Data Analysis](https://www.kaggle.com/datasets/porinitahoque/parkinsons-disease-pd-data-analysis) | Medical | status | 3564 | 564 | 753 | 5.32 |  |
| d046 | [Stroke Risk](https://www.kaggle.com/datasets/mahatiratusher/stroke-risk-prediction-dataset) | Medical | At_Risk | 27056 | 2500 | 16 | 9.82 |  |
| d047 | [Stunting Wasting Dataset](https://www.kaggle.com/datasets/jabirmuktabir/stunting-wasting-dataset) | Medical | Stunting_binary | 10000 | 2197 | 4 | 3.55 |  |
| d048 | [Support Health Data for Death Prediction](https://archive.ics.uci.edu/dataset/880/support2) | Medical | target | 9105 | 2360 | 35 | 2.86 |  |
| d049 | [Cardiotocography](https://archive.ics.uci.edu/dataset/193/cardiotocography) | Medical | NSP | 2126 | 471 | 30 | 3.51 |  |
| d050 | [Hepatitis C Virus (HCV) for Egyptian Patients](https://archive.ics.uci.edu/dataset/503/hepatitis+c+virus+hcv+for+egyptian+patients) | Medical | Target | 1385 | 336 | 28 | 3.12 |  |
| d051 | [Anomaly detection in helicopter](https://www.kaggle.com/datasets/nagasai524/anomaly-detection-in-helicopter/data) | Predictive maintenance | Lavel | 161 | 62 | 16383 | 1.6 |  |
| d052 | [High-Speed Train Bogie Vibration & Fault Diagnosis](https://www.kaggle.com/datasets/ziya07/high-speed-train-bogie-vibration-and-fault-diagnosis) | Predictive maintenance | condition | 1215 | 215 | 486 | 4.65 |  |
| d053 | [AI4I 2020 Predictive Maintenance](https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset) | Predictive maintenance | Machine failure | 10000 | 339 | 6 | 28.5 |  |
| d054 | [Annealing](https://archive.ics.uci.edu/dataset/3/annealing) | Predictive maintenance | Label | 798 | 190 | 84 | 3.2 |  |
| d055 | [APS Failure at Scania Trucks](https://archive.ics.uci.edu/dataset/421/aps+failure+at+scania+trucks) | Predictive maintenance | class | 30000 | 500 | 170 | 59.0 | prepared 30k subset |
| d056 | [Climate Model Simulation Crashes](https://archive.ics.uci.edu/dataset/252/climate+model+simulation+crashes) | Predictive maintenance | outcome | 540 | 494 | 18 | 10.74 | majority-positive |
| d057 | [HTRU2 (pulsar candidates)](https://archive.ics.uci.edu/dataset/372/htru2) | Predictive maintenance | Class | 17898 | 1639 | 8 | 9.92 |  |
| d058 | [Ionosphere](https://archive.ics.uci.edu/dataset/52/ionosphere) | Predictive maintenance | target | 351 | 126 | 34 | 1.79 |  |
| d059 | [MIT-BIH Arrhythmia (ECG, binary)](https://www.kaggle.com/code/redpen12/anomaly-detection-with-cnn-autoencoders/input) | Predictive maintenance | Label | 21892 | 3774 | 187 | 4.8 |  |

Two tasks have a positive majority (d018, d056); they are kept in all-task tables and excluded from the 57-task minority-positive summary. d033 predicts police-report availability, not fraud. Provisionally related task pairs: d018/d021, d023/d025, d043/d044, d016/d033, d010/d013. The per-task predictor exclusions and file checksums are in `experiments/B1_broad_benchmark/datasets.json`.
