
If the subscription is new and providers haven’t been registered yet.
Register providers:

az provider register --namespace Microsoft.Storage
az provider register --namespace Microsoft.Web
az provider register --namespace Microsoft.Insights
az provider register --namespace Microsoft.OperationalInsights
az provider register --namespace Microsoft.CognitiveServices
az provider register --namespace Microsoft.ManagedIdentity

Check status:

az provider show --namespace Microsoft.Storage --query registrationState

From terraform/:
az login
terraform init
terraform plan
terraform apply
Outputs:

document_intelligence_endpoint = "https://di-pdfocrpoc-4r771p-a8126.cognitiveservices.azure.com/"
function_app_name = "func-pdfocrpoc-4r771p"
input_container = "input-pdf"
output_container = "output-json"
resource_group_name = "rg-pdfocrpoc-4r771p"
storage_account_name = "stpdfocrpoc4r771p"


Then from function-app/:
func azure functionapp publish <function_app_name_from_output>
func azure functionapp publish func-pdfocrpoc-4r771p --python

Copy PDFs from local folder using Python script
python upload_pdfs.py