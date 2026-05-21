
class EventForm:
    def __init__(self, title='', description='', event_date=''):
        self.title = title
        self.description = description
        self.event_date = event_date
    
    def validate(self):
        errors = []
        if not self.title:
            errors.append('Название обязательно')
        if not self.event_date:
            errors.append('Дата обязательна')
        return len(errors) == 0, errors