# /pro/main.py
import uvicorn
import os

if __name__ == "__main__":
    # Set the python path to include the 'pro' directory so that 
    # 'viral_video_machine' can be imported as a package.
    # This is a good practice for execution scripts.
    os.environ['PYTHONPATH'] = os.getcwd()

    # We run the app from the 'api' module, targeting the 'app' instance
    uvicorn.run("viral_video_machine.api:app", host="0.0.0.0", port=8000, reload=True)
