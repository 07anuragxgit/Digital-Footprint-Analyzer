DROP TABLE IF EXISTS User_Data_Map;
DROP TABLE IF EXISTS Breach_Logs;
DROP TABLE IF EXISTS Users;
DROP TABLE IF EXISTS Platforms;
DROP TABLE IF EXISTS Data_Types;
DROP TABLE IF EXISTS Permissions;

CREATE TABLE Users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE Platforms (
    platform_id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_name TEXT NOT NULL UNIQUE
);

CREATE TABLE Data_Types (
    data_id INTEGER PRIMARY KEY AUTOINCREMENT,
    data_type TEXT NOT NULL UNIQUE,
    sensitivity_level TEXT NOT NULL CHECK(sensitivity_level IN ('Low', 'Medium', 'High'))
);

CREATE TABLE Permissions (
    permission_id INTEGER PRIMARY KEY AUTOINCREMENT,
    permission_type TEXT NOT NULL UNIQUE
);

CREATE TABLE User_Data_Map (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    platform_id INTEGER NOT NULL,
    data_id INTEGER NOT NULL,
    permission_id INTEGER NOT NULL,
    FOREIGN KEY(user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY(platform_id) REFERENCES Platforms(platform_id) ON DELETE CASCADE,
    FOREIGN KEY(data_id) REFERENCES Data_Types(data_id) ON DELETE CASCADE,
    FOREIGN KEY(permission_id) REFERENCES Permissions(permission_id) ON DELETE CASCADE
);

CREATE TABLE Breach_Logs (
    breach_id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform_id INTEGER NOT NULL,
    breach_date TEXT NOT NULL,
    severity TEXT NOT NULL CHECK(severity IN ('Low', 'Medium', 'High', 'Critical')),
    FOREIGN KEY(platform_id) REFERENCES Platforms(platform_id) ON DELETE CASCADE
);

-- Seed Initial Permissions
INSERT INTO Permissions (permission_type) VALUES ('Allowed'), ('Denied'), ('Limited');
