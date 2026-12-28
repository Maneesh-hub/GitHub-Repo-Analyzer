# For validating the incoming URL.
from pydantic import BaseModel,HttpUrl   # We could manually validate every incoming request using Python conditions.However, Pydantic provides automatic validation and integrates directly with FastAPI.

class RepositoryRequest(BaseModel):  #"RepositoryRequest" represents the incoming request
    url:HttpUrl                      #"HttpUrl" validates whether the supplied value is a valid HTTP or HTTPS URL