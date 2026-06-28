from flask_login import UserMixin

class User(UserMixin):
    def __init__(self, id, first_name, last_name, email, role, languages=None, profile_photo=None):
        self.id = id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.role = role
        self.languages = languages
        self.profile_photo = profile_photo