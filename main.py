from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.properties import ObjectProperty, StringProperty, NumericProperty
from kivy.clock import Clock
from viewmodels.notes_viewmodel import NotesViewModel
from models.note import Note

class NoteListItem(BoxLayout):
    title = StringProperty('')
    preview = StringProperty('')
    updated_at = StringProperty('')
    
    def __init__(self, note, on_select, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.padding = 10
        self.spacing = 5
        self.size_hint_y = None
        self.height = 100
        
        self.note = note
        self.title = note.title
        self.preview = (note.content[:50] + '...') if note.content and len(note.content) > 50 else (note.content or '')
        
        # Format date nicely
        try:
            date_obj = datetime.fromisoformat(note.updated_at.replace('Z', '+00:00'))
            self.updated_at = date_obj.strftime('%Y-%m-%d %H:%M')
        except:
            self.updated_at = note.updated_at.split('T')[0] if note.updated_at else ''
        
        self.on_select = on_select
        
        # Create UI elements
        title_label = Label(
            text=self.title, 
            font_size='18sp', 
            bold=True,
            size_hint_y=None,
            height=30,
            text_size=(None, None),
            halign='left',
        )
        title_label.bind(texture_size=title_label.setter('size'))
        
        preview_label = Label(
            text=self.preview,
            font_size='14sp',
            color=(0.6, 0.6, 0.6, 1),
            size_hint_y=None,
            height=30,
            text_size=(None, None),
            halign='left'
        )
        preview_label.bind(texture_size=preview_label.setter('size'))
        
        date_label = Label(
            text=self.updated_at,
            font_size='12sp',
            color=(0.4, 0.4, 0.4, 1),
            size_hint_y=None,
            height=20
        )
        
        self.add_widget(title_label)
        self.add_widget(preview_label)
        self.add_widget(date_label)
    
    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.on_select(self.note)
            return True
        return super().on_touch_down(touch)

class NotesView(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.viewmodel = NotesViewModel()
        self.orientation = 'vertical'
        self.padding = 10
        self.spacing = 10
        self.build_ui()
        Clock.schedule_once(self.refresh_notes, 0)
    
    def build_ui(self):
        # Create header buttons
        header = BoxLayout(size_hint_y=None, height=50, spacing=10)
        new_btn = Button(text='New Note', on_press=lambda x: self.show_note_editor())
        refresh_btn = Button(text='Refresh', on_press=lambda x: self.refresh_notes())
        header.add_widget(new_btn)
        header.add_widget(refresh_btn)
        self.add_widget(header)
        
        # Create scroll view for notes
        self.scroll_view = ScrollView()
        self.notes_grid = GridLayout(cols=1, size_hint_y=None, spacing=5)
        self.notes_grid.bind(minimum_height=self.notes_grid.setter('height'))
        self.scroll_view.add_widget(self.notes_grid)
        self.add_widget(self.scroll_view)
    
    def refresh_notes(self, dt=0):
        self.notes_grid.clear_widgets()
        
        notes = self.viewmodel.get_all_notes()
        for note in notes:
            item = NoteListItem(note, self.on_note_selected)
            self.notes_grid.add_widget(item)
        
        self.notes_grid.height = len(notes) * 120
    
    def on_note_selected(self, note):
        self.viewmodel.set_current_note(note)
        popup = NoteEditorPopup(
            viewmodel=self.viewmodel,
            on_dismiss=self.refresh_notes
        )
        popup.open()
    
    def show_note_editor(self):
        self.viewmodel.clear_current_note()
        popup = NoteEditorPopup(
            viewmodel=self.viewmodel,
            on_dismiss=self.refresh_notes
        )
        popup.open()

class NoteEditorPopup(Popup):
    def __init__(self, viewmodel, on_dismiss=None, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Edit Note'
        self.size_hint = (0.9, 0.8)
        self.viewmodel = viewmodel
        self.on_dismiss_callback = on_dismiss
        self.build_ui()
        self.setup_fields()
    
    def build_ui(self):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        self.title_input = TextInput(
            hint_text='Title', size_hint_y=None, height=40, multiline=False
        )
        content.add_widget(self.title_input)
        
        self.content_input = TextInput(hint_text='Content', size_hint_y=1)
        content.add_widget(self.content_input)
        
        buttons = BoxLayout(size_hint_y=None, height=50, spacing=10)
        save_btn = Button(text='Save', on_press=lambda x: self.save_note())
        cancel_btn = Button(text='Cancel', on_press=lambda x: self.dismiss())
        delete_btn = Button(text='Delete', on_press=lambda x: self.delete_note())
        
        buttons.add_widget(save_btn)
        buttons.add_widget(cancel_btn)
        buttons.add_widget(delete_btn)
        content.add_widget(buttons)
        
        self.add_widget(content)
    
    def setup_fields(self):
        if self.viewmodel.current_note:
            note = self.viewmodel.current_note
            self.title_input.text = note.title
            self.content_input.text = note.content
        else:
            self.title_input.text = ''
            self.content_input.text = ''
    
    def save_note(self):
        title = self.title_input.text
        content = self.content_input.text
        
        if self.viewmodel.current_note:
            result, error = self.viewmodel.update_note(
                self.viewmodel.current_note.id, title, content
            )
        else:
            result, error = self.viewmodel.create_note(title, content)
        
        if error:
            self.show_error(error)
        else:
            self.dismiss()
    
    def delete_note(self):
        if self.viewmodel.current_note:
            success, error = self.viewmodel.delete_note(self.viewmodel.current_note.id)
            if error:
                self.show_error(error)
            else:
                self.dismiss()
        else:
            self.show_error("No note to delete")
    
    def show_error(self, message):
        error_popup = Popup(
            title='Error',
            content=Label(text=message),
            size_hint=(0.6, 0.3)
        )
        error_popup.open()
    
    def on_dismiss(self):
        if self.on_dismiss_callback:
            self.on_dismiss_callback()
        return super().on_dismiss()

class NotesApp(App):
    def build(self):
        return NotesView()

if __name__ == '__main__':
    NotesApp().run()