import os
import pickle
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import PhotoImage
from pygame import mixer

class Player(tk.Frame):
	def __init__(self, master=None):
		super().__init__(master)
		self.master = master
		self.pack()
		
		# Initialize mixer with error handling
		try:
			mixer.init()
		except Exception as e:
			messagebox.showerror("Error", f"Failed to initialize audio: {str(e)}")
			return

		# Get the directory where the script is located
		self.base_dir = os.path.dirname(os.path.abspath(__file__))
		self.pickle_file = os.path.join(self.base_dir, 'songs.pickle')

		# Load existing playlist
		if os.path.exists(self.pickle_file):
			try:
				with open(self.pickle_file, 'rb') as f:
					self.playlist = pickle.load(f)
			except Exception as e:
				messagebox.showwarning("Warning", f"Failed to load playlist: {str(e)}")
				self.playlist = []
		else:
			self.playlist = []

		self.current = 0
		self.paused = True
		self.played = False

		self.create_frames()
		self.track_widgets()
		self.control_widgets()
		self.tracklist_widgets()

		self.master.bind('<Left>', self.prev_song)
		self.master.bind('<space>', self.play_pause_song)
		self.master.bind('<Right>', self.next_song)

	def create_frames(self):
		self.track = tk.LabelFrame(self, text='Song Track', 
					font=("times new roman",15,"bold"),
					bg="grey",fg="white",bd=5,relief=tk.GROOVE)
		self.track.config(width=410,height=300)
		self.track.grid(row=0, column=0, padx=10)

		self.tracklist = tk.LabelFrame(self, text=f'PlayList - {str(len(self.playlist))}',
							font=("times new roman",15,"bold"),
							bg="grey",fg="white",bd=5,relief=tk.GROOVE)
		self.tracklist.config(width=190,height=400)
		self.tracklist.grid(row=0, column=1, rowspan=3, pady=5)

		self.controls = tk.LabelFrame(self,
							font=("times new roman",15,"bold"),
							bg="white",fg="white",bd=2,relief=tk.GROOVE)
		self.controls.config(width=410,height=80)
		self.controls.grid(row=2, column=0, pady=5, padx=10)

	def track_widgets(self):
		self.canvas = tk.Label(self.track, image=img)
		self.canvas.configure(width=400, height=240)
		self.canvas.grid(row=0,column=0)

		self.songtrack = tk.Label(self.track, font=("times new roman",16,"bold"),
						bg="white",fg="dark blue")
		self.songtrack['text'] = 'Musicxy MP3 Player'
		self.songtrack.config(width=30, height=1)
		self.songtrack.grid(row=1,column=0,padx=10)

	def control_widgets(self):
		self.loadSongs = tk.Button(self.controls, bg='green', fg='white', font=10)
		self.loadSongs['text'] = 'Load Songs'
		self.loadSongs['command'] = self.retrieve_songs
		self.loadSongs.grid(row=0, column=0, padx=10)

		self.prev = tk.Button(self.controls, image=prev)
		self.prev['command'] = self.prev_song
		self.prev.grid(row=0, column=1)

		self.pause = tk.Button(self.controls, image=pause)
		self.pause['command'] = self.pause_song
		self.pause.grid(row=0, column=2)

		self.next = tk.Button(self.controls, image=next_)
		self.next['command'] = self.next_song
		self.next.grid(row=0, column=3)

		self.volume = tk.DoubleVar(self)
		self.slider = tk.Scale(self.controls, from_ = 0, to = 10, orient = tk.HORIZONTAL)
		self.slider['variable'] = self.volume
		self.slider.set(8)
		mixer.music.set_volume(0.8)
		self.slider['command'] = self.change_volume
		self.slider.grid(row=0, column=4, padx=5)


	def tracklist_widgets(self):
		self.scrollbar = tk.Scrollbar(self.tracklist, orient=tk.VERTICAL)
		self.scrollbar.grid(row=0,column=1, rowspan=5, sticky='ns')

		self.list = tk.Listbox(self.tracklist, selectmode=tk.SINGLE,
					 yscrollcommand=self.scrollbar.set, selectbackground='sky blue')
		self.enumerate_songs()
		self.list.config(height=22)
		self.list.bind('<Double-1>', self.play_song) 

		self.scrollbar.config(command=self.list.yview)
		self.list.grid(row=0, column=0, rowspan=5)

	def retrieve_songs(self):
		self.songlist = []
		directory = filedialog.askdirectory()
		
		if not directory:  # User cancelled
			return
			
		print(f"Selected directory: {directory}")
		
		# Clear existing playlist
		self.playlist = []
		self.list.delete(0, tk.END)
		
		# Find all MP3 files
		for root_, dirs, files in os.walk(directory):
			for file in files:
				if file.lower().endswith('.mp3'):
					path = os.path.join(root_, file)
					if os.path.exists(path):  # Verify file exists
						self.songlist.append(path)
						print(f"Found MP3 file: {path}")

		if not self.songlist:
			messagebox.showinfo("Info", "No MP3 files found in the selected directory")
			return

		# Save the playlist
		try:
			with open(self.pickle_file, 'wb') as f:
				pickle.dump(self.songlist, f)
		except Exception as e:
			messagebox.showerror("Error", f"Failed to save playlist: {str(e)}")
			return

		self.playlist = self.songlist
		self.tracklist['text'] = f'PlayList - {str(len(self.playlist))}'
		self.enumerate_songs()
		print(f"Successfully loaded {len(self.playlist)} songs")

	def enumerate_songs(self):
		for index, song in enumerate(self.playlist):
			self.list.insert(index, os.path.basename(song))

	def play_pause_song(self, event):
		if self.paused:
			self.play_song()
		else:
			self.pause_song()

	def play_song(self, event=None):
		if not self.playlist:
			messagebox.showinfo("Info", "No songs in playlist")
			return

		if event is not None:
			try:
				self.current = self.list.curselection()[0]
			except IndexError:
				self.current = 0
			for i in range(len(self.playlist)):
				self.list.itemconfigure(i, bg="white")

		try:
			song_path = self.playlist[self.current]
			if not os.path.exists(song_path):
				messagebox.showerror("Error", f"File not found: {song_path}")
				return

			mixer.music.load(song_path)
			self.songtrack['anchor'] = 'w' 
			self.songtrack['text'] = os.path.basename(song_path)

			self.pause['image'] = play
			self.paused = False
			self.played = True
			self.list.activate(self.current) 
			self.list.itemconfigure(self.current, bg='sky blue')

			mixer.music.play()
		except Exception as e:
			messagebox.showerror("Error", f"Failed to play song: {str(e)}")

	def pause_song(self):
		if not self.playlist:
			return
			
		try:
			if not self.paused:
				self.paused = True
				mixer.music.pause()
				self.pause['image'] = pause
			else:
				if not self.played:
					self.play_song()
				self.paused = False
				mixer.music.unpause()
				self.pause['image'] = play
		except Exception as e:
			messagebox.showerror("Error", f"Failed to control playback: {str(e)}")

	def prev_song(self, event=None):
		if not self.playlist:
			return
			
		self.master.focus_set()
		if self.current > 0:
			self.current -= 1
		else:
			self.current = len(self.playlist) - 1
		if self.current < len(self.playlist) - 1:
			self.list.itemconfigure(self.current + 1, bg='white')
		self.play_song()

	def next_song(self, event=None):
		if not self.playlist:
			return
			
		self.master.focus_set()
		if self.current < len(self.playlist) - 1:
			self.current += 1
		else:
			self.current = 0
		if self.current > 0:
			self.list.itemconfigure(self.current - 1, bg='white')
		self.play_song()

	def change_volume(self, event=None):
		try:
			self.v = self.volume.get()
			mixer.music.set_volume(self.v / 10)
		except Exception as e:
			messagebox.showerror("Error", f"Failed to change volume: {str(e)}")

# ----------------------------- Main -------------------------------------------

if __name__ == '__main__':
	root = tk.Tk()
	root.geometry('600x400')
	root.title('Musicxy')

	# Get the directory where the script is located
	base_dir = os.path.dirname(os.path.abspath(__file__))
	icons_dir = os.path.join(base_dir, 'icons')

	try:
		img = PhotoImage(file=os.path.join(icons_dir, 'music.gif'))
		next_ = PhotoImage(file=os.path.join(icons_dir, 'next.gif'))
		prev = PhotoImage(file=os.path.join(icons_dir, 'previous.gif'))
		play = PhotoImage(file=os.path.join(icons_dir, 'play.gif'))
		pause = PhotoImage(file=os.path.join(icons_dir, 'pause.gif'))
	except Exception as e:
		messagebox.showerror("Error", f"Failed to load icons: {str(e)}")
		root.destroy()
		exit()

	app = Player(master=root)
	app.mainloop()