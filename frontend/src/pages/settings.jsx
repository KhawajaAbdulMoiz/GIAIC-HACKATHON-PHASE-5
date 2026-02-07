import React, { useState, useEffect } from 'react';
import {
  Box,
  Typography,
  Paper,
  TextField,
  Button,
  List,
  ListItem,
  ListItemText,
  ListItemSecondaryAction,
  IconButton,
  Alert,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  DialogContentText,
  Fab,
  Chip
} from '@mui/material';
import { 
  Add as AddIcon, 
  Edit as EditIcon, 
  Delete as DeleteIcon, 
  Close as CloseIcon 
} from '@mui/icons-material';
import { ApiClient } from '@/lib/api';

const SettingsPage = () => {
  const [tags, setTags] = useState([]);
  const [newTagName, setNewTagName] = useState('');
  const [newTagColor, setNewTagColor] = useState('#000000');
  const [editingTag, setEditingTag] = useState(null);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [showForm, setShowForm] = useState(false);

  useEffect(() => {
    fetchTags();
  }, []);

  const fetchTags = async () => {
    try {
      const tagsData = await ApiClient.getTags();
      setTags(tagsData);
    } catch (err) {
      setError('Failed to fetch tags');
      console.error('Error fetching tags:', err);
    }
  };

  const handleCreateTag = async () => {
    if (!newTagName.trim()) {
      setError('Tag name is required');
      return;
    }

    try {
      const newTag = {
        name: newTagName.trim(),
        color: newTagColor
      };

      const createdTag = await ApiClient.createTag(newTag);
      setTags([...tags, createdTag]);
      setNewTagName('');
      setNewTagColor('#000000');
      setSuccess('Tag created successfully');
      setShowForm(false);
    } catch (err) {
      setError('Failed to create tag');
      console.error('Error creating tag:', err);
    }
  };

  const handleUpdateTag = async () => {
    if (!editingTag.name.trim()) {
      setError('Tag name is required');
      return;
    }

    try {
      const updatedTag = {
        name: editingTag.name.trim(),
        color: editingTag.color
      };

      const result = await ApiClient.updateTag(editingTag.id, updatedTag);
      
      setTags(tags.map(tag => tag.id === editingTag.id ? result : tag));
      setEditingTag(null);
      setSuccess('Tag updated successfully');
    } catch (err) {
      setError('Failed to update tag');
      console.error('Error updating tag:', err);
    }
  };

  const handleDeleteTag = async (tagId) => {
    try {
      await ApiClient.deleteTag(tagId);
      setTags(tags.filter(tag => tag.id !== tagId));
      setConfirmDelete(null);
      setSuccess('Tag deleted successfully');
    } catch (err) {
      setError('Failed to delete tag');
      console.error('Error deleting tag:', err);
    }
  };

  const startEditing = (tag) => {
    setEditingTag({...tag});
  };

  const cancelEditing = () => {
    setEditingTag(null);
  };

  return (
    <Box sx={{ p: 3 }}>
      <Typography variant="h4" gutterBottom>
        Settings
      </Typography>
      
      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
      {success && <Alert severity="success" sx={{ mb: 2 }}>{success}</Alert>}
      
      <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
          <Typography variant="h5" gutterBottom>
            Manage Tags
          </Typography>
          <Fab 
            color="primary" 
            size="small" 
            onClick={() => setShowForm(!showForm)}
            sx={{ mb: 2 }}
          >
            {showForm ? <CloseIcon /> : <AddIcon />}
          </Fab>
        </Box>
        
        {showForm && (
          <Box sx={{ mb: 3, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
            <Typography variant="h6" gutterBottom>
              Create New Tag
            </Typography>
            <Box sx={{ display: 'flex', gap: 2, alignItems: 'center' }}>
              <TextField
                label="Tag Name"
                value={newTagName}
                onChange={(e) => setNewTagName(e.target.value)}
                fullWidth
              />
              <input
                type="color"
                value={newTagColor}
                onChange={(e) => setNewTagColor(e.target.value)}
                style={{ width: '60px', height: '40px', border: '1px solid #ccc', borderRadius: '4px' }}
              />
              <Button 
                variant="contained" 
                color="primary" 
                onClick={handleCreateTag}
                startIcon={<AddIcon />}
              >
                Create Tag
              </Button>
              <Button 
                variant="outlined" 
                color="secondary" 
                onClick={() => {
                  setShowForm(false);
                  setNewTagName('');
                  setNewTagColor('#000000');
                }}
              >
                Cancel
              </Button>
            </Box>
          </Box>
        )}

        <List>
          {tags.length === 0 ? (
            <ListItem>
              <ListItemText primary="No tags found" />
            </ListItem>
          ) : (
            tags.map((tag) => (
              <ListItem key={tag.id} divider>
                {editingTag && editingTag.id === tag.id ? (
                  <>
                    <Box sx={{ flex: 1, display: 'flex', gap: 2, alignItems: 'center' }}>
                      <TextField
                        value={editingTag.name}
                        onChange={(e) => setEditingTag({...editingTag, name: e.target.value})}
                        fullWidth
                      />
                      <input
                        type="color"
                        value={editingTag.color}
                        onChange={(e) => setEditingTag({...editingTag, color: e.target.value})}
                        style={{ width: '50px', height: '40px', border: '1px solid #ccc', borderRadius: '4px' }}
                      />
                      <Button 
                        variant="contained" 
                        color="primary" 
                        onClick={handleUpdateTag}
                        startIcon={<EditIcon />}
                      >
                        Update
                      </Button>
                      <Button 
                        variant="outlined" 
                        color="secondary" 
                        onClick={cancelEditing}
                      >
                        Cancel
                      </Button>
                    </Box>
                  </>
                ) : (
                  <>
                    <ListItemText 
                      primary={
                        <Chip 
                          label={tag.name} 
                          style={{ backgroundColor: tag.color, color: 'white' }} 
                        />
                      } 
                      secondary={`ID: ${tag.id}`}
                    />
                    <ListItemSecondaryAction>
                      <IconButton 
                        edge="end" 
                        aria-label="edit" 
                        onClick={() => startEditing(tag)}
                      >
                        <EditIcon />
                      </IconButton>
                      <IconButton 
                        edge="end" 
                        aria-label="delete" 
                        onClick={() => setConfirmDelete(tag)}
                        color="error"
                      >
                        <DeleteIcon />
                      </IconButton>
                    </ListItemSecondaryAction>
                  </>
                )}
              </ListItem>
            ))
          )}
        </List>
      </Paper>
      
      {/* Confirmation dialog for deletion */}
      <Dialog
        open={!!confirmDelete}
        onClose={() => setConfirmDelete(null)}
      >
        <DialogTitle>Delete Tag</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Are you sure you want to delete the tag "{confirmDelete?.name}"? 
            This action cannot be undone.
          </DialogContentText>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setConfirmDelete(null)}>Cancel</Button>
          <Button 
            onClick={() => handleDeleteTag(confirmDelete?.id)} 
            color="error"
          >
            Delete
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};

export default SettingsPage;