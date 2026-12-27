// =============================================================================
// RiskLens — Power Query M Scripts (All 16 Tables)
// Set parameter DataFolderPath to your local data/processed directory.
// =============================================================================
let DataFolderPath = "C:/Users/Ayush Bhushan/Desktop/B.tech CSE AIML/Data_Analytics_Portfolio/PowerBI_Projects/RiskLens/data/processed" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true] in DataFolderPath

// --- Table: dim_date ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_date.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: dim_geography ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_geography.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: dim_branch ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_branch.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: dim_loan_product ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_loan_product.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: dim_macro_scenario ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_macro_scenario.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: dim_customer ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_customer.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_credit_score_history ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_credit_score_history.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_loan_applications ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_loan_applications.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_loans ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_loans.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_repayments ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_repayments.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_transactions ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_transactions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_fraud_alerts ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_fraud_alerts.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_risk_predictions ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_risk_predictions.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_model_metrics ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_model_metrics.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_shap_summary ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_shap_summary.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: fact_loss_forecast ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/fact_loss_forecast.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted

// --- Table: dim_repayment_date (Role-Playing Date Dimension for Repayment Due Dates) ---
let Source = Csv.Document(File.Contents(DataFolderPath & "/dim_date.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.None]), Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]) in Promoted
