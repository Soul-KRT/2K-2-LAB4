import os
import struct
import argparse
def read_id3v1(file_path):
    try:
        with open(file_path, 'rb') as f:
            f.seek(-128, os.SEEK_END)
            tag_data = f.read(128) 
        if tag_data[:3] != b'TAG':
            return None, None
        # Формат для struct.unpack согласно Таблице 2:
        fmt = '3s30s30s30s4s28sbbb'
        unpacked = struct.unpack(fmt, tag_data)

        # Декодируем байты в текст, убирая пустые символы
        fields = [str(x.decode('cp1251', errors='ignore').strip('\x00')) if isinstance(x, bytes) else x for x in unpacked]
        
        tag_dict = {
            'title': fields[1],
            'artist': fields[2],
            'album': fields[3],
            'year': fields[4],
            'comment': fields[5],
            'zero': fields[6],
            'track': fields[7],
            'genre': fields[8]
        }
        return tag_dict, tag_data
    except Exception as e:
        print(f"Ошибка при чтении {file_path}: {e}")
        return None, None

def update_tags(file_path, new_track, new_genre):
    tag_dict, raw_data = read_id3v1(file_path)
    if not raw_data: return

    # Если трек или жанр не проставлены (равны 0 или 255), ставим свои [cite: 12]
    current_track = tag_dict['track']
    current_genre = tag_dict['genre']
    
    track_to_set = new_track if current_track == 0 else current_track
    genre_to_set = new_genre if current_genre == 255 else current_genre

    # Собираем данные обратно с помощью struct.pack
    fmt = '3s30s30s30s4s28sbbb'
    new_tag_data = struct.pack(fmt, 
        b'TAG',
        tag_dict['title'].encode('cp1251')[:30].ljust(30, b'\x00'),
        tag_dict['artist'].encode('cp1251')[:30].ljust(30, b'\x00'),
        tag_dict['album'].encode('cp1251')[:30].ljust(30, b'\x00'),
        tag_dict['year'].encode('cp1251')[:4].ljust(4, b'\x00'),
        tag_dict['comment'].encode('cp1251')[:28].ljust(28, b'\x00'),
        0, # zero-byte
        track_to_set,
        genre_to_set
    )

    with open(file_path, 'r+b') as f:
        f.seek(-128, os.SEEK_END)
        f.write(new_tag_data)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("dir", help="Путь к папке с mp3")
    parser.add_argument("-d", action="store_true", help="Вывести 16-ричный дамп [cite: 11]")
    parser.add_argument("new_genre", type=int, help="Номер жанра для автозаполнения [cite: 12]")
    
    args = parser.parse_args()

    for file in os.listdir(args.dir):
        if file.lower().endswith('.mp3'):
            path = os.path.join(args.dir, file)
            tag, raw = read_id3v1(path)
            
            if tag:
                # Вывод: [исполнитель] [трек] [альбом] [cite: 10]
                print(f"[{tag['artist']}] [{tag['title']}] [{tag['album']}]")
                
                if args.d:
                    print(f"Dump: {raw.hex(' ')}")


                # Автоматически проставляем трек (например, 1) и жанр [cite: 12]
                update_tags(path, 1, args.new_genre)

if __name__ == "__main__":
    main()