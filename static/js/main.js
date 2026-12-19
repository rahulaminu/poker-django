const themes = ["classic", "ocean", "royal"];
const themeStorageKey = "poker-django-theme";
const themeFeedback = document.getElementById("theme-feedback");
const musicPlayer = document.getElementById("background-music");
const musicToggle = document.getElementById("music-toggle");
const musicVolume = document.getElementById("music-volume");
const musicVolumeValue = document.getElementById("music-volume-value");
const musicFeedback = document.getElementById("music-feedback");

function showDialog(dialogId) {
    const dialog = document.getElementById(dialogId);
    if (dialog && !dialog.open) {
        dialog.showModal();
    }
}

document.querySelectorAll("button[aria-haspopup='dialog']").forEach((button) => {
    button.addEventListener("click", () => showDialog(button.getAttribute("aria-controls")));
});

document.querySelectorAll("dialog").forEach((dialog) => {
    dialog.querySelectorAll("[data-dialog-close]").forEach((button) => {
        button.addEventListener("click", () => dialog.close());
    });

    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) {
            dialog.close();
        }
    });
});

document.querySelectorAll("[data-auth-switch]").forEach((button) => {
    button.addEventListener("click", () => {
        const selectedView = button.dataset.authSwitch;
        document.querySelectorAll("[data-auth-panel]").forEach((panel) => {
            panel.hidden = panel.dataset.authPanel !== selectedView;
        });
        const heading = document.getElementById("auth-dialog-title");
        if (heading) {
            heading.textContent = selectedView === "register" ? "Daftar akun" : "Masuk";
        }
    });
});

const requestedAuthView = new URLSearchParams(window.location.search).get("auth");
if (requestedAuthView === "login" || requestedAuthView === "register") {
    document.querySelectorAll("[data-auth-panel]").forEach((panel) => {
        panel.hidden = panel.dataset.authPanel !== requestedAuthView;
    });
    const heading = document.getElementById("auth-dialog-title");
    if (heading) {
        heading.textContent = requestedAuthView === "register" ? "Daftar akun" : "Masuk";
    }
    showDialog("auth-dialog");
}

function applyTheme(theme, persist = false) {
    if (!themes.includes(theme)) {
        theme = "classic";
    }

    document.documentElement.dataset.theme = theme;
    document.querySelectorAll("input[name='theme']").forEach((input) => {
        input.checked = input.value === theme;
    });

    if (persist) {
        try {
            localStorage.setItem(themeStorageKey, theme);
            if (themeFeedback) {
                themeFeedback.textContent = "Tema disimpan di perangkat ini.";
            }
        } catch (error) {
            console.error("Could not save the selected poker theme.", error);
            if (themeFeedback) {
                themeFeedback.textContent = "Tema diterapkan, tetapi tidak dapat disimpan di browser ini.";
            }
        }
    }
}

let savedTheme = "classic";
try {
    const storedTheme = localStorage.getItem(themeStorageKey);
    if (themes.includes(storedTheme)) {
        savedTheme = storedTheme;
    }
} catch (error) {
    console.error("Could not read the saved poker theme.", error);
    if (themeFeedback) {
        themeFeedback.textContent = "Pengaturan tema tidak tersedia di browser ini.";
    }
}
applyTheme(savedTheme);

document.querySelectorAll("input[name='theme']").forEach((input) => {
    input.addEventListener("change", () => applyTheme(input.value, true));
});

if (musicPlayer && musicToggle && musicVolume && musicVolumeValue && musicFeedback) {
    const musicTracks = [
        {
            src: musicPlayer.dataset.trackOne,
            name: musicPlayer.dataset.nameOne,
        },
        {
            src: musicPlayer.dataset.trackTwo,
            name: musicPlayer.dataset.nameTwo,
        },
    ];
    let currentTrackIndex = 0;
    let musicMuted = false;
    let playbackStarted = false;

    function updateMusicToggle() {
        musicPlayer.muted = musicMuted;
        musicToggle.setAttribute("aria-pressed", String(musicMuted));
        if (!playbackStarted) {
            musicToggle.textContent = "Mulai musik";
        } else {
            musicToggle.textContent = musicMuted ? "Nyalakan suara" : "Matikan suara";
        }
    }

    async function playCurrentTrack() {
        if (playbackStarted) {
            return;
        }


        const track = musicTracks[currentTrackIndex];
        if (!track || !track.src) {
            playbackStarted = false;
            updateMusicToggle();
            musicFeedback.textContent = "Playlist musik belum tersedia.";
            return;
        }

        musicPlayer.src = track.src;
        try {
            await musicPlayer.play();
            playbackStarted = true;
            updateMusicToggle();
            musicFeedback.textContent = `Sedang diputar: ${track.name}.`;
        } catch (error) {
            playbackStarted = false;
            updateMusicToggle();
            if (error.name === "NotAllowedError") {
                musicFeedback.textContent = "Browser memblokir putar otomatis. Tekan Mulai musik untuk mulai.";
                return;
            }
            console.error("Could not play the default background track.", error);
            musicFeedback.textContent = "Musik tidak dapat diputar. Periksa file audio lokal.";
        }
    }

    musicVolume.addEventListener("input", () => {
        const volume = Number(musicVolume.value);
        musicPlayer.volume = volume / 100;
        musicVolumeValue.value = `${volume}%`;
        musicVolumeValue.textContent = `${volume}%`;
    });
    musicPlayer.volume = Number(musicVolume.value) / 100;

    musicToggle.addEventListener("click", () => {
        if (!playbackStarted) {
            musicMuted = false;
            updateMusicToggle();
            void playCurrentTrack();
            return;
        }

        musicMuted = !musicMuted;
        updateMusicToggle();
        musicFeedback.textContent = musicMuted
            ? "Suara dimatikan. Musik tetap berjalan."
            : "Suara dinyalakan.";
    });

    musicPlayer.addEventListener("ended", () => {
        if (!playbackStarted) {
            return;
        }
        currentTrackIndex = (currentTrackIndex + 1) % musicTracks.length;
        void playCurrentTrack();
    });

    musicPlayer.addEventListener("error", () => {
        playbackStarted = false;
        updateMusicToggle();
        musicFeedback.textContent = "File playlist lokal tidak ditemukan atau formatnya tidak didukung.";
    });

    updateMusicToggle();
    const urlParams = new URLSearchParams(window.location.search);
    const nextParam = urlParams.get("next");
    if (nextParam) {
        const nextInputs = document.querySelectorAll("input[name='next']");
        nextInputs.forEach(input => input.value = nextParam);
    }
    void playCurrentTrack();
}