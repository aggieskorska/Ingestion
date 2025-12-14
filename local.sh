cd function_apps
pip install -r requirements.txt -t .python_packages/lib/site-packages
zip -r functionapp.zip .

az functionapp deployment source config-zip \
  --resource-group rg-dev-ingestion-smarthome \
  --name func-app-smarthome-dev \
  --src functionapp.zip

rm functionapp.zip