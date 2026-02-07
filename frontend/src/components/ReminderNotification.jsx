import React, { useState, useEffect } from 'react';
import { 
  Snackbar, 
  Alert, 
  AlertTitle, 
  IconButton, 
  Badge, 
  Popover, 
  List, 
  ListItem, 
  ListItemText, 
  ListItemIcon, 
  Divider, 
  Typography, 
  Box,
  Button
} from '@mui/material';
import { 
  Notifications, 
  NotificationsActive, 
  NotificationsNone, 
  Close,
  Alarm,
  EventRepeat
} from '@mui/icons-material';
import ReminderService from '../services/reminder_service';

const ReminderNotification = ({ userId }) => {
  const [activeReminders, setActiveReminders] = useState([]);
  const [anchorEl, setAnchorEl] = useState(null);
  const [snackbarOpen, setSnackbarOpen] = useState(false);
  const [snackbarMessage, setSnackbarMessage] = useState('');

  // Fetch reminders when component mounts or when userId changes
  useEffect(() => {
    if (userId) {
      fetchReminders();
      
      // Set up polling to check for new reminders (in a real app, this would be WebSocket-based)
      const interval = setInterval(fetchReminders, 30000); // Check every 30 seconds
      
      return () => clearInterval(interval);
    }
  }, [userId]);

  const fetchReminders = async () => {
    try {
      // In a real implementation, this would fetch reminders for the user
      // For now, we'll simulate with mock data
      const mockReminders = [
        {
          id: '1',
          task_id: 'task1',
          task_title: 'Complete project proposal',
          scheduled_time: new Date(Date.now() + 5 * 60000), // 5 minutes from now
          status: 'scheduled',
          created_at: new Date()
        },
        {
          id: '2',
          task_id: 'task2',
          task_title: 'Team meeting',
          scheduled_time: new Date(Date.now() + 15 * 60000), // 15 minutes from now
          status: 'scheduled',
          created_at: new Date()
        }
      ];
      
      setActiveReminders(mockReminders);
      
      // Check if any reminders are due now
      const dueReminders = mockReminders.filter(reminder => 
        new Date(reminder.scheduled_time) <= new Date() && 
        reminder.status === 'scheduled'
      );
      
      if (dueReminders.length > 0) {
        showSnackbar(`You have ${dueReminders.length} reminder(s) due now!`);
      }
    } catch (error) {
      console.error('Error fetching reminders:', error);
    }
  };

  const showSnackbar = (message) => {
    setSnackbarMessage(message);
    setSnackbarOpen(true);
  };

  const handleSnackbarClose = (event, reason) => {
    if (reason === 'clickaway') {
      return;
    }
    setSnackbarOpen(false);
  };

  const handleNotificationClick = (event) => {
    setAnchorEl(event.currentTarget);
  };

  const handlePopoverClose = () => {
    setAnchorEl(null);
  };

  const open = Boolean(anchorEl);
  const id = open ? 'reminder-popover' : undefined;

  return (
    <>
      {/* Notification Icon with Badge */}
      <IconButton 
        color="inherit" 
        onClick={handleNotificationClick}
        aria-describedby={id}
        size="large"
      >
        <Badge badgeContent={activeReminders.length} color="error">
          {activeReminders.length > 0 ? <NotificationsActive /> : <Notifications />}
        </Badge>
      </IconButton>

      {/* Popover with reminder list */}
      <Popover
        id={id}
        open={open}
        anchorEl={anchorEl}
        onClose={handlePopoverClose}
        anchorOrigin={{
          vertical: 'bottom',
          horizontal: 'center',
        }}
        transformOrigin={{
          vertical: 'top',
          horizontal: 'center',
        }}
      >
        <Box sx={{ width: 350, p: 2 }}>
          <Typography variant="h6" gutterBottom>
            Upcoming Reminders ({activeReminders.length})
          </Typography>
          
          {activeReminders.length === 0 ? (
            <Box sx={{ display: 'flex', flexDirection: 'column', alignItems: 'center', py: 4 }}>
              <NotificationsNone sx={{ fontSize: 60, color: 'action.disabled', mb: 2 }} />
              <Typography variant="body1" color="text.secondary">
                No upcoming reminders
              </Typography>
            </Box>
          ) : (
            <List dense>
              {activeReminders.map((reminder) => {
                const timeRemaining = ReminderService.getTimeRemaining(reminder.scheduled_time);
                const isOverdue = timeRemaining.isOverdue;
                
                return (
                  <React.Fragment key={reminder.id}>
                    <ListItem>
                      <ListItemIcon>
                        {isOverdue ? <Alarm color="error" /> : <EventRepeat color={timeRemaining.totalMinutes < 10 ? "warning" : "primary"} />}
                      </ListItemIcon>
                      <ListItemText
                        primary={reminder.task_title}
                        secondary={
                          <React.Fragment>
                            <Typography component="span" variant="body2" color="text.primary">
                              {ReminderService.formatDate(reminder.scheduled_time)}
                            </Typography>
                            <br />
                            <Typography component="span" variant="caption" color={isOverdue ? "error" : timeRemaining.totalMinutes < 10 ? "warning" : "text.secondary"}>
                              {isOverdue 
                                ? "OVERDUE" 
                                : `In ${ReminderService.formatTimeRemaining(reminder.scheduled_time)}`}
                            </Typography>
                          </React.Fragment>
                        }
                      />
                      <Box display="flex" flexDirection="column" alignItems="flex-end">
                        <Button 
                          size="small" 
                          variant="outlined"
                          onClick={() => {
                            // In a real implementation, this would navigate to the task
                            console.log(`Navigating to task ${reminder.task_id}`);
                            handlePopoverClose();
                          }}
                        >
                          View
                        </Button>
                        <Typography variant="caption" color="text.secondary" sx={{ mt: 1 }}>
                          {new Date(reminder.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        </Typography>
                      </Box>
                    </ListItem>
                    <Divider component="li" />
                  </React.Fragment>
                );
              })}
            </List>
          )}
        </Box>
      </Popover>

      {/* Snackbar for due reminders */}
      <Snackbar
        open={snackbarOpen}
        autoHideDuration={6000}
        onClose={handleSnackbarClose}
        anchorOrigin={{ vertical: 'top', horizontal: 'right' }}
      >
        <Alert
          onClose={handleSnackbarClose}
          severity="info"
          variant="filled"
          sx={{ width: '100%' }}
        >
          <AlertTitle>Reminder Alert</AlertTitle>
          {snackbarMessage}
        </Alert>
      </Snackbar>
    </>
  );
};

export default ReminderNotification;