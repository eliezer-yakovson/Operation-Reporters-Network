# שם המשתמש שלך בדוקר האב
USERNAME="eliezer206568107"

# רשימת השירותים כפי שמופיעים אצלך ב-docker images
SERVICES=(
  "operationreportersnetwork-ingestion_service"
  "operationreportersnetwork-mongodb_loader_service"
  "operationreportersnetwork-clean_service"
  "operationreportersnetwork-analytics_service"
  "operationreportersnetwork-elastic_indexer"
  "operationreportersnetwork-query_api"
  "operationreportersnetwork-dashboard"
)

for LOCAL_NAME in "${SERVICES[@]}"; do
  # הסרת הקידומת operationreportersnetwork- לצורך שם היעד בדוקר האב
  REMOTE_NAME="${LOCAL_NAME#operationreportersnetwork-}"

  echo "------------------------------------------------"
  echo "Processing $LOCAL_NAME..."
  
  # תיוג התמונה המקומית תחת שם המשתמש שלך עם תגית latest
  echo "Tagging as $USERNAME/$REMOTE_NAME:latest"
  docker tag "${LOCAL_NAME}:latest" "${USERNAME}/${REMOTE_NAME}:latest"

  if [ $? -eq 0 ]; then
    echo "Pushing ${USERNAME}/${REMOTE_NAME}:latest..."
    docker push "${USERNAME}/${REMOTE_NAME}:latest"
  else
    echo "ERROR: Could not find or tag image $LOCAL_NAME"
  fi
done

echo "------------------------------------------------"
echo "Done! All images processed."