from pymongo import MongoClient, errors
from pymongo.server_api import ServerApi
from bson.objectid import ObjectId


class CatsDatabase:
    """Клас для управління базою даних котів у MongoDB"""
    
    def __init__(self, connection_string="mongodb://localhost:27017/"):
        """
        Ініціалізація підключення до MongoDB
        
        Args:
            connection_string: URI для підключення до MongoDB
        """
        try:
            self.client = MongoClient(connection_string, server_api=ServerApi('1'))
            self.db = self.client['cats_database']
            self.collection = self.db['cats']
            # Перевірка підключення
            self.client.admin.command('ping')
            print("✓ Успішно підключено до MongoDB")
        except errors.ConnectionFailure as e:
            print(f"✗ Помилка підключення до MongoDB: {e}")
            raise
        except Exception as e:
            print(f"✗ Несподівана помилка: {e}")
            raise

    def create_cat(self, name, age, features):
        """
        Створення нового запису кота (Create)
        
        Args:
            name: ім'я кота
            age: вік кота
            features: список характеристик кота
            
        Returns:
            ObjectId створеного документа або None у разі помилки
        """
        try:
            cat_document = {
                "name": name,
                "age": age,
                "features": features
            }
            result = self.collection.insert_one(cat_document)
            print(f"✓ Кота '{name}' успішно додано з ID: {result.inserted_id}")
            return result.inserted_id
        except errors.PyMongoError as e:
            print(f"✗ Помилка при створенні запису: {e}")
            return None

    def read_all_cats(self):
        """
        Виведення всіх котів з колекції (Read)
        
        Returns:
            Список всіх документів котів
        """
        try:
            cats = list(self.collection.find())
            if not cats:
                print("База даних порожня. Котів не знайдено.")
                return []
            
            print(f"\n{'='*60}")
            print(f"Всього котів у базі даних: {len(cats)}")
            print(f"{'='*60}")
            
            for cat in cats:
                self._print_cat_info(cat)
            
            return cats
        except errors.PyMongoError as e:
            print(f"✗ Помилка при читанні даних: {e}")
            return []

    def read_cat_by_name(self, name):
        """
        Пошук кота за ім'ям (Read)
        
        Args:
            name: ім'я кота для пошуку
            
        Returns:
            Документ кота або None, якщо не знайдено
        """
        try:
            cat = self.collection.find_one({"name": name})
            if cat:
                print(f"\n{'='*60}")
                print(f"Знайдено кота з ім'ям '{name}':")
                print(f"{'='*60}")
                self._print_cat_info(cat)
                return cat
            else:
                print(f"✗ Кота з ім'ям '{name}' не знайдено в базі даних.")
                return None
        except errors.PyMongoError as e:
            print(f"✗ Помилка при пошуку кота: {e}")
            return None

    def update_cat_age(self, name, new_age):
        """
        Оновлення віку кота за ім'ям (Update)
        
        Args:
            name: ім'я кота
            new_age: новий вік кота
            
        Returns:
            True якщо оновлення успішне, False інакше
        """
        try:
            result = self.collection.update_one(
                {"name": name},
                {"$set": {"age": new_age}}
            )
            
            if result.matched_count > 0:
                print(f"✓ Вік кота '{name}' успішно оновлено на {new_age} років")
                return True
            else:
                print(f"✗ Кота з ім'ям '{name}' не знайдено")
                return False
        except errors.PyMongoError as e:
            print(f"✗ Помилка при оновленні віку: {e}")
            return False

    def add_feature_to_cat(self, name, new_feature):
        """
        Додавання нової характеристики до кота (Update)
        
        Args:
            name: ім'я кота
            new_feature: нова характеристика для додавання
            
        Returns:
            True якщо додавання успішне, False інакше
        """
        try:
            result = self.collection.update_one(
                {"name": name},
                {"$addToSet": {"features": new_feature}}
            )
            
            if result.matched_count > 0:
                if result.modified_count > 0:
                    print(f"✓ Характеристику '{new_feature}' успішно додано до кота '{name}'")
                else:
                    print(f"ℹ Характеристика '{new_feature}' вже існує у кота '{name}'")
                return True
            else:
                print(f"✗ Кота з ім'ям '{name}' не знайдено")
                return False
        except errors.PyMongoError as e:
            print(f"✗ Помилка при додаванні характеристики: {e}")
            return False

    def delete_cat_by_name(self, name):
        """
        Видалення кота за ім'ям (Delete)
        
        Args:
            name: ім'я кота для видалення
            
        Returns:
            True якщо видалення успішне, False інакше
        """
        try:
            result = self.collection.delete_one({"name": name})
            
            if result.deleted_count > 0:
                print(f"✓ Кота '{name}' успішно видалено з бази даних")
                return True
            else:
                print(f"✗ Кота з ім'ям '{name}' не знайдено")
                return False
        except errors.PyMongoError as e:
            print(f"✗ Помилка при видаленні кота: {e}")
            return False

    def delete_all_cats(self):
        """
        Видалення всіх котів з колекції (Delete)
        
        Returns:
            Кількість видалених документів
        """
        try:
            # Додаткова перевірка для безпеки
            confirm = input("⚠ УВАГА! Ви дійсно хочете видалити ВСІ записи? (так/ні): ")
            if confirm.lower() != 'так':
                print("Операцію скасовано")
                return 0
            
            result = self.collection.delete_many({})
            print(f"✓ Видалено {result.deleted_count} записів з бази даних")
            return result.deleted_count
        except errors.PyMongoError as e:
            print(f"✗ Помилка при видаленні всіх записів: {e}")
            return 0

    def _print_cat_info(self, cat):
        """
        Допоміжна функція для форматованого виведення інформації про кота
        
        Args:
            cat: документ кота з MongoDB
        """
        print(f"\nID: {cat['_id']}")
        print(f"Ім'я: {cat['name']}")
        print(f"Вік: {cat['age']} років")
        print(f"Характеристики: {', '.join(cat['features'])}")
        print("-" * 60)

    def close_connection(self):
        """Закриття підключення до MongoDB"""
        try:
            self.client.close()
            print("✓ З'єднання з MongoDB закрито")
        except Exception as e:
            print(f"✗ Помилка при закритті з'єднання: {e}")


def display_menu():
    """Виведення головного меню"""
    print("\n" + "="*60)
    print("СИСТЕМА УПРАВЛІННЯ БАЗОЮ ДАНИХ КОТІВ")
    print("="*60)
    print("1. Додати нового кота")
    print("2. Показати всіх котів")
    print("3. Знайти кота за ім'ям")
    print("4. Оновити вік кота")
    print("5. Додати характеристику коту")
    print("6. Видалити кота")
    print("7. Видалити всіх котів")
    print("8. Вихід")
    print("="*60)


def main():
    """Головна функція програми"""
    
    # Підключення до MongoDB
    # Для MongoDB Atlas замініть на ваш connection string:
    # MONGO_URI = "mongodb+srv://username:password@cluster.mongodb.net/"
    MONGO_URI = "mongodb://localhost:27017/"
    
    try:
        db = CatsDatabase(MONGO_URI)
        
        # Додавання тестових даних, якщо база порожня
        if db.collection.count_documents({}) == 0:
            print("\nБаза даних порожня. Додаємо тестові дані...")
            db.create_cat("barsik", 3, ["ходить в капці", "дає себе гладити", "рудий"])
            db.create_cat("murzik", 5, ["любить спати", "чорний", "м'якенький"])
            db.create_cat("liza", 2, ["грайлива", "сіра", "любить молоко"])
        
        # Головний цикл програми
        while True:
            display_menu()
            choice = input("\nВиберіть опцію (1-8): ").strip()
            
            if choice == "1":
                name = input("Введіть ім'я кота: ").strip()
                try:
                    age = int(input("Введіть вік кота: ").strip())
                    features_input = input("Введіть характеристики через кому: ").strip()
                    features = [f.strip() for f in features_input.split(",") if f.strip()]
                    db.create_cat(name, age, features)
                except ValueError:
                    print("✗ Невірний формат віку. Спробуйте ще раз.")
            
            elif choice == "2":
                db.read_all_cats()
            
            elif choice == "3":
                name = input("Введіть ім'я кота для пошуку: ").strip()
                db.read_cat_by_name(name)
            
            elif choice == "4":
                name = input("Введіть ім'я кота: ").strip()
                try:
                    new_age = int(input("Введіть новий вік: ").strip())
                    db.update_cat_age(name, new_age)
                except ValueError:
                    print("✗ Невірний формат віку. Спробуйте ще раз.")
            
            elif choice == "5":
                name = input("Введіть ім'я кота: ").strip()
                feature = input("Введіть нову характеристику: ").strip()
                db.add_feature_to_cat(name, feature)
            
            elif choice == "6":
                name = input("Введіть ім'я кота для видалення: ").strip()
                db.delete_cat_by_name(name)
            
            elif choice == "7":
                db.delete_all_cats()
            
            elif choice == "8":
                print("\nДякуємо за використання програми!")
                break
            
            else:
                print("✗ Невірний вибір. Спробуйте ще раз.")
        
        # Закриття підключення
        db.close_connection()
    
    except Exception as e:
        print(f"\n✗ Критична помилка: {e}")
        print("Програма завершена з помилкою.")


if __name__ == "__main__":
    main()