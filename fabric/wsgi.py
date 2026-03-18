import os
import sys
import site
import inspect
from dotenv import load_dotenv
from os.path import join, dirname

# Load environment variables
dotenv_path = join(dirname(__file__), '.env')
load_dotenv(dotenv_path)

# Root directory of the project
root_dir = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))

# Add the site-packages of the virtualenv
site.addsitedir(f'{root_dir}/env/Lib/site-packages')

# Add the app’s directory to the PYTHONPATH
sys.path.append(root_dir)

# Import and create the app
from fabric import create_app
application = create_app()