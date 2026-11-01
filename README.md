# \# Student Career Recommendation System

# 

# A Flask-based web application that helps students explore suitable career paths based on their skills, interests, educational background, and experience.

# 

# \## About the Project

# 

# The Student Career Recommendation System is designed to help students identify potential career opportunities through a machine learning-based recommendation system.

# 

# Students can register, log in, provide their details, and receive career recommendations. Administrators can manage and monitor student information.

# 

# \## Features

# 

# \- Student Registration and Login

# \- Admin Login and Dashboard

# \- Student Profile Management

# \- Machine Learning-Based Career Recommendations

# \- Career and Skill Information

# \- Recommendation History

# \- Secure Password Hashing

# \- MySQL Database Integration



## \## Screenshots



### 1\. Home Page

&#x20; !\[Home Page](screenshots/homepage.png)







#### 2\. Student Registration

&#x20; !\[Student Registration](screenshots/student-register.png)





#### 3\. Student Login

&#x20; !\[Student Login](screenshots/student-login.png)

#### 

#### 4\. Student Dashboard

&#x20; !\[Student Dashboard](screenshots/student-dashboard.png)





#### 5\. Career Recommendation Results

&#x20; !\[Career Recommendation Results](screenshots/career-recommendations.png)





#### 6\. Admin Dashboard

&#x20;  !\[Admin Dashboard](screenshots/admin-dashboard.png)





# \## Technologies Used

# 

# | Technology | Purpose |

# |---|---|

# | Python | Backend programming |

# | Flask | Web framework |

# | MySQL | Database |

# | HTML | Web page structure |

# | CSS | Styling |

# | Pandas | Data processing |

# | Scikit-learn | Machine learning |

# | Joblib | Saving and loading ML models |

# 

# \## Project Structure

# 

# ```text

# student-career-system/

# │

# ├── app.py

# ├── test\_ml.py

# ├── .gitignore

# │

# ├── ml/

# │   ├── career\_dataset.csv

# │   ├── career\_model.pkl

# │   ├── preprocessor.pkl

# │   └── test\_dataset.py

# │

# └── templates/

# ```

# 

# \## Installation and Setup

# 

# \### 1. Clone the Repository

# 

# ```bash

# git clone https://github.com/smeganathan2004-ops/student-career-recommendation-system.git

# ```

# 

# \### 2. Navigate to the Project Folder

# 

# ```bash

# cd student-career-recommendation-system

# ```

# 

# \### 3. Create a Virtual Environment

# 

# ```bash

# python -m venv venv

# ```

# 

# \### 4. Activate the Virtual Environment

# 

# Windows:

# 

# ```bash

# venv\\Scripts\\activate

# ```

# 

# \### 5. Install Required Packages

# 

# ```bash

# pip install flask mysql-connector-python pandas scikit-learn joblib python-dotenv

# ```

# 

# \### 6. Configure Environment Variables

# 

# Create a `.env` file in the project root folder:

# 

# ```env

# FLASK\_SECRET\_KEY=your\_secret\_key

# DB\_PASSWORD=your\_mysql\_password

# ```

# 

# Configure the MySQL database and required tables before running the application.

# 

# \*\*Note:\*\* Never upload your `.env` file or database passwords to GitHub.

# 

# \### 7. Run the Application

# 

# ```bash

# python app.py

# ```

# 

# Open your browser and visit:

# 

# ```text

# http://127.0.0.1:5000/

# ```

# 

# \## Machine Learning

# 

# The project uses a machine learning model to generate career recommendations based on student-related input data.

# 

# Model files are stored in the `ml/` directory.

# 

# \## Future Enhancements

# 

# \- More career recommendations

# \- Improved recommendation accuracy

# \- Additional student analytics

# \- Enhanced admin dashboard

# \- Improved user interface

# 

# \## Author

# 

# \*\*Meganathan\*\*

# 

# GitHub: https://github.com/smeganathan2004-ops

# 

# \---

# 

# ⭐ If you find this project useful, consider giving it a star!	

