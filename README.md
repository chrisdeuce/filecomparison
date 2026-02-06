
## Prerequisites

1. Google Cloud Project with **Drive API** enabled
2. Service Account with **JSON key** created
3. Both `.docx` files shared with the **service account email** (at least Viewer access)
4. File IDs of both documents (from Google Drive URL)

## Setup Instructions

1. **Create secrets in your GitHub repository**

   Go to:  
   Settings → Secrets and variables → Actions → New repository secret

   | Secret name                        | Value                                                                 |
   |------------------------------------|-----------------------------------------------------------------------|
   | `GOOGLE_SERVICE_ACCOUNT_JSON`      | Entire contents of the service account `.json` key file              |
   | `DRIVE_FILE1_ID`                   | File ID of the first document                                         |
   | `DRIVE_FILE2_ID`                   | File ID of the second document (the one you're comparing against)    |

2. **Push the code**

   ```bash
   git add .
   git commit -m "Initial DOCX Drive comparator"
   git push