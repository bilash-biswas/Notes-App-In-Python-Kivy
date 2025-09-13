from models.note import NotesModel, Note

class NotesViewModel:
    def __init__(self):
        self.model = NotesModel()
        self.notes = self.get_all_notes()
        self.current_note = None
    
    def get_all_notes(self):
        return self.model.get_all_notes()
    
    def get_note(self, note_id):
        return self.model.get_note(note_id)
    
    def create_note(self, title, content):
        if not title.strip():
            return None, "Title cannot be empty"
        
        note = self.model.create_note(title.strip(), content.strip())
        self.notes = self.get_all_notes()
        return note, None
    
    def update_note(self, note_id, title, content):
        if not title.strip():
            return None, "Title cannot be empty"
        
        note = self.model.update_note(note_id, title.strip(), content.strip())
        if note:
            self.notes = self.get_all_notes()
            return note, None
        return None, "Note not found"
    
    def delete_note(self, note_id):
        success = self.model.delete_note(note_id)
        if success:
            self.notes = self.get_all_notes()
            return True, None
        return False, "Note not found"
    
    def set_current_note(self, note):
        self.current_note = note
    
    def clear_current_note(self):
        self.current_note = None